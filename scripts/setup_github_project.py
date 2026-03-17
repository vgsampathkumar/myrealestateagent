#!/usr/bin/env python3
"""Setup GitHub Project Roadmap and fields using GitHub CLI.
Usage: python scripts/setup_github_project.py --repo-owner vgsampathkumar --repo-name myrealestateagent
Requires: gh CLI installed and authenticated, git available.
"""
import argparse
import json
import shutil
import subprocess
import sys


def run(cmd, capture=True, check=False):
    try:
        if capture:
            r = subprocess.run(cmd, capture_output=True, text=True, check=check)
            return r.stdout
        else:
            subprocess.run(cmd, check=check)
            return ''
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {' '.join(cmd)}", file=sys.stderr)
        if e.stdout:
            print(e.stdout, file=sys.stderr)
        if e.stderr:
            print(e.stderr, file=sys.stderr)
        if check:
            raise
        return None


def ensure_tool(name, fallback=None):
    path = shutil.which(name) or (fallback if fallback and shutil.which(fallback) else None)
    if not path:
        print(f"Required tool '{name}' not found in PATH.", file=sys.stderr)
        sys.exit(1)
    return path


def gh_api_graphql(gh, query, extra_f=None):
    cmd = [gh, 'api', 'graphql', '-f', f'query={query}']
    if extra_f:
        for k, v in extra_f.items():
            cmd.extend(['-f', f'{k}={v}'])
    return run(cmd)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo-owner', default='vgsampathkumar')
    p.add_argument('--repo-name', default='myrealestateagent')
    p.add_argument('--project-names', default='Project Roadmap,Product Roadmap')
    p.add_argument('--gh-owner', default='vgsampathkumar')
    args = p.parse_args()

    gh = ensure_tool('gh', fallback=r"C:\Program Files\GitHub CLI\gh.exe")
    git = ensure_tool('git')

    # Ensure we're in a git repo
    if run([git, 'rev-parse', '--is-inside-work-tree']) is None:
        print('Not a git repo or git not configured. Run this from repo root.', file=sys.stderr)
        sys.exit(1)

    remote_url = f"https://github.com/{args.repo_owner}/{args.repo_name}.git"
    try:
        existing = run([git, 'remote', 'get-url', 'origin'])
    except Exception:
        existing = None
    if not existing:
        run([git, 'remote', 'add', 'origin', remote_url], capture=False)
        print(f"Added remote origin -> {remote_url}")
    else:
        print(f"Remote origin already set: {existing.strip()}")

    run([git, 'branch', '-M', 'main'], capture=False)
    print("Pushing branch 'main' to origin...")
    push_res = run([git, 'push', '-u', 'origin', 'main'])
    if push_res is None:
        print('git push failed. Resolve authentication or repo issues and re-run.', file=sys.stderr)
        sys.exit(1)
    print('Code pushed to', remote_url)

    # Find existing projects via GraphQL
    repo_query = '''query($owner: String!, $name: String!) { repository(owner: $owner, name: $name) { projectsV2(first:50) { nodes { id title } } } }'''
    out = gh_api_graphql(gh, repo_query, {'owner': args.repo_owner, 'name': args.repo_name})
    project_id = None
    found_title = None
    nodes = []
    if out:
        try:
            parsed = json.loads(out)
            nodes = parsed['data']['repository']['projectsV2']['nodes']
        except Exception:
            nodes = []
    if not nodes:
        # fallback
        plist = run([gh, 'project', 'list', '--owner', args.gh_owner, '--repo', f"{args.repo_owner}/{args.repo_name}", '--format', 'json'])
        if plist:
            try:
                nodes = json.loads(plist)
            except Exception:
                nodes = []

    names = [n.strip() for n in args.project_names.split(',')]
    for n in nodes:
        for nm in names:
            if n.get('title') == nm:
                project_id = n.get('id')
                found_title = n.get('title')
                break
        if project_id:
            break

    if not project_id:
        print('Project not found. Creating Project Roadmap...')
        create_out = run([gh, 'project', 'create', '--owner', args.gh_owner, '--repo', f"{args.repo_owner}/{args.repo_name}", '--name', 'Project Roadmap', '--body', f'Product roadmap for {args.repo_name}', '--template', 'table', '--format', 'json'])
        if not create_out:
            print('Failed to create project. Exiting.', file=sys.stderr)
            sys.exit(1)
        try:
            created = json.loads(create_out)
            project_id = created['id']
            found_title = created['title']
        except Exception:
            print('Could not parse project create output.', file=sys.stderr)
            sys.exit(1)

    print(f'Found project: {found_title} (id: {project_id})')

    # helper: add single-select field
    def add_select_field(project_id, field_name, options):
        opts = [{'name': o} for o in options]
        settings_json = json.dumps({'options': opts})
        # escape quotes for embedding in GraphQL string
        escaped = settings_json.replace('"', '\\"')
        mutation = f'mutation {{ addProjectV2Field(input:{{projectId:"{project_id}", name:"{field_name}", dataType:SINGLE_SELECT, settings:"{escaped}" }}) {{ projectV2Field {{ id }} }} }}'
        res = run([gh, 'api', 'graphql', '-f', f'query={mutation}'])
        if res is None:
            print(f'Failed to add select field {field_name}', file=sys.stderr)
        else:
            print(f'Added/updated select field: {field_name}')

    # Add fields
    print('Creating fields (best-effort). If any mutation fails, review the project in the web UI.')
    add_select_field(project_id, 'Status', ['Backlog', 'Planning', 'Ready', 'In Development', 'In Testing', 'Done', 'Blocked'])
    add_select_field(project_id, 'Priority', ['Critical', 'High', 'Medium', 'Low'])
    add_select_field(project_id, 'Type', ['Epic', 'Story', 'Task', 'Bug', 'Documentation'])

    # Estimate (NUMBER)
    mutation_num = f'mutation {{ addProjectV2Field(input:{{projectId:"{project_id}", name:"Estimate", dataType:NUMBER }}) {{ projectV2Field {{ id }} }} }}'
    run([gh, 'api', 'graphql', '-f', f'query={mutation_num}'])
    print('Added Estimate (NUMBER) field')

    # Owner (SINGLE_LINE_TEXT)
    mutation_text = f'mutation {{ addProjectV2Field(input:{{projectId:"{project_id}", name:"Owner", dataType:SINGLE_LINE_TEXT }}) {{ projectV2Field {{ id }} }} }}'
    run([gh, 'api', 'graphql', '-f', f'query={mutation_text}'])
    print('Added Owner (Text) field')

    # Sprint (TEXT)
    mutation_sprint = f'mutation {{ addProjectV2Field(input:{{projectId:"{project_id}", name:"Sprint", dataType:SINGLE_LINE_TEXT }}) {{ projectV2Field {{ id }} }} }}'
    run([gh, 'api', 'graphql', '-f', f'query={mutation_sprint}'])
    print('Added Sprint (Text) field')

    # Due Date (DATE)
    mutation_date = f'mutation {{ addProjectV2Field(input:{{projectId:"{project_id}", name:"Due Date", dataType:DATE }}) {{ projectV2Field {{ id }} }} }}'
    run([gh, 'api', 'graphql', '-f', f'query={mutation_date}'])
    print('Added Due Date')

    print(f"Done. Open the project page to review fields and adjust options:\nhttps://github.com/{args.repo_owner}/{args.repo_name}/projects")


if __name__ == '__main__':
    main()
