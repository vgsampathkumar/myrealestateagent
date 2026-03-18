Run the setup script to push your local code and attempt to configure the Projects fields.

Prerequisites

- Install Git: https://git-scm.com/
- Install GitHub CLI (`gh`): https://cli.github.com/
- Authenticate `gh` locally: `gh auth login` (use web browser flow or token stored locally)
- Run this script from the root of your local repo (where `.git` is present)

Usage (PowerShell)

```powershell
# From repo root
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\setup_github_project.ps1
```

What it does

- Adds `origin` remote if missing and pushes `main` branch
- Looks for a Projects v2 board named "Project Roadmap" or "Product Roadmap"
- Attempts to create fields: Status, Priority, Type, Estimate, Owner, Sprint, Due Date

Notes

- The script uses `gh api graphql` (authenticated via `gh`) and performs best-effort mutations. If any mutation fails, open the Project in the web UI and add fields manually (see your `GITHUB_SETUP_GUIDE.md`).
- No tokens are sent via chat; all operations run locally under your `gh` authentication.
