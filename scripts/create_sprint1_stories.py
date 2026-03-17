#!/usr/bin/env python3
"""Create Sprint-1 stories in the Project Roadmap using GitHub CLI.
Requires: gh CLI installed and authenticated.
Usage: python scripts/create_sprint1_stories.py --project-id 2 --owner vgsampathkumar
"""
import shutil
import subprocess
import sys
import argparse


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(r.stdout)
        return r.stdout
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {' '.join(cmd)}", file=sys.stderr)
        print(e.stderr, file=sys.stderr)
        return None


def ensure_gh(explicit=None):
    if explicit:
        return explicit
    gh = shutil.which('gh') or shutil.which('gh.exe')
    if gh:
        return gh
    # common Windows install path fallback
    fallback = r"C:\Program Files\GitHub CLI\gh.exe"
    if shutil.which(fallback):
        return fallback
    print("gh not found in PATH. Install GitHub CLI and run 'gh auth login'.", file=sys.stderr)
    sys.exit(1)


def create_item(gh, project_id, owner, title, body):
    cmd = [gh, 'project', 'item-create', str(project_id), '--owner', owner, '--title', title, '--body', body, '--format', 'json']
    return run(cmd)


ITEMS = [
    {
        'title': 'Story: Technical design — Smart Search & API Aggregation',
        'body': 'Type: Story\nPriority: High\nOwner: Senior Developer\nTask: Complete `.github/agents/TechnicalDesign.template.md` covering adapters, schema, retries, and testing plan. Submit to Manager for approval before coding.'
    },
    {
        'title': 'Story: Integrate Zillow API — Apex & Cary, NC',
        'body': 'Type: Story\nPriority: High\nOwner: Senior Developer\nTask: Integrate Zillow API to fetch property listings for Apex and Cary, NC. Implement provider adapter and normalization.'
    },
    {
        'title': 'Story: Filter — Lot Size > 0.25 acres',
        'body': 'Type: Story\nPriority: Medium\nOwner: Senior Developer\nTask: Implement filter: Lot Size > 0.25 acres. Include normalization from sqft and unit tests.'
    },
    {
        'title': 'Story: Filter — East-facing houses (keyword + metadata)',
        'body': 'Type: Story\nPriority: Medium\nOwner: Senior Developer\nTask: Implement keyword-based East-facing filter (metadata + description). Provide tests and examples.'
    }
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--project-id', '-p', type=int, default=2)
    p.add_argument('--owner', '-o', default='vgsampathkumar')
    p.add_argument('--gh', help='explicit path to gh executable')
    args = p.parse_args()

    gh = ensure_gh(args.gh)
    for it in ITEMS:
        print(f"Creating: {it['title']}")
        create_item(gh, args.project_id, args.owner, it['title'], it['body'])


if __name__ == '__main__':
    main()
