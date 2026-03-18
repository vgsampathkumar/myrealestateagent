# PowerShell script to push local repo and configure GitHub Projects (Project Roadmap)
# Usage: run in the root of your local `myrealestateagent` repo after `gh auth login`

param(
    [string]$RepoOwner = "vgsampathkumar",
    [string]$RepoName = "myrealestateagent",
    [string]$ProjectNames = "Project Roadmap,Product Roadmap",
    [string]$GhOwner = "vgsampathkumar"
)

function ExitWith($msg) { Write-Host "ERROR: $msg" -ForegroundColor Red; exit 1 }

# 1) Prereqs
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { ExitWith "GitHub CLI (gh) is not installed. Install and run 'gh auth login' first." }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { ExitWith "git is not installed." }
if (-not (Test-Path .git)) { ExitWith "Run this script from the repo root (where the .git folder is)." }

# 2) Add remote (if missing) and push
$remoteUrl = "https://github.com/$RepoOwner/$RepoName.git"
try {
    $existing = git remote get-url origin 2>$null
}
catch { $existing = $null }
if (-not $existing) {
    git remote add origin $remoteUrl
    Write-Host "Added remote origin -> $remoteUrl"
}
else {
    Write-Host "Remote origin already set: $existing"
}

git branch -M main
Write-Host "Pushing branch 'main' to origin..."
git push -u origin main
if ($LASTEXITCODE -ne 0) { ExitWith "git push failed. Resolve authentication or repo issues and re-run." }
Write-Host "Code pushed to $remoteUrl"

# 3) Locate Projects V2 board by name (tries multiple names)
$names = $ProjectNames -split ',' | ForEach-Object { $_.Trim() }
$projectId = $null
$foundTitle = $null

$repoQuery = @'
query(
    $owner: String!,
    $name: String!
) {
    repository(owner: $owner, name: $name) {
        projectsV2(first: 50) { nodes { id title } }
    }
}
'@

$out = & gh api graphql -f query="$repoQuery" -f owner="$RepoOwner" -f name="$RepoName" 2>&1
if ($LASTEXITCODE -ne 0) { Write-Host ("gh graphql query failed: {0}" -f $out) -ForegroundColor Yellow; $resp = $null }
else {
    try { $resp = $out | ConvertFrom-Json } catch { Write-Host ("Failed parsing gh output: {0}" -f $out) -ForegroundColor Yellow; $resp = $null }
}
if (-not $resp) {
    Write-Host "Could not query repository projects via GraphQL. Attempting fallback via 'gh project list'..." -ForegroundColor Yellow
    $out2 = & gh project list --owner $GhOwner --repo "$RepoOwner/$RepoName" --format json 2>&1
    if ($LASTEXITCODE -ne 0) { Write-Host ("'gh project list' failed: {0}" -f $out2) -ForegroundColor Yellow; $nodes = @() }
    else {
        try { $plist = $out2 | ConvertFrom-Json; $nodes = $plist } catch { Write-Host ("Failed parsing 'gh project list' output: {0}" -f $out2) -ForegroundColor Yellow; $nodes = @() }
    }
}
else {
    $nodes = $resp.data.repository.projectsV2.nodes
}
foreach ($n in $nodes) {
    foreach ($nm in $names) {
        if ($n.title -eq $nm) { $projectId = $n.id; $foundTitle = $n.title }
    }
}

if (-not $projectId) {
    Write-Host "Project not found. Creating 'Project Roadmap' in the repository..." -ForegroundColor Yellow
    $createOut = & gh project create --owner $GhOwner --repo "$RepoOwner/$RepoName" --name "Project Roadmap" --body "Product roadmap for $RepoName" --template table --format json 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host ("Failed to create project: {0}" -f $createOut) -ForegroundColor Red
        Write-Host "Script will stop before making project-field changes." -ForegroundColor Yellow
        exit 0
    }
    try {
        $created = $createOut | ConvertFrom-Json
        if ($created.id) { $projectId = $created.id; $foundTitle = $created.title }
    }
    catch {
        Write-Host ("Could not parse project create output: {0}" -f $createOut) -ForegroundColor Yellow
        Write-Host "Script will stop before making project-field changes." -ForegroundColor Yellow
        exit 0
    }
}

Write-Host "Found project: $foundTitle (id: $projectId)"

# 4) Helper to add a SINGLE_SELECT field
function Add-SelectField($projectId, $fieldName, $options) {
    # Build settings JSON safely and escape quotes for embedding in GraphQL
    $opts = @()
    foreach ($o in $options) { $opts += @{ name = $o } }
    $settingsObj = @{ options = $opts }
    $settingsJson = $settingsObj | ConvertTo-Json -Compress
    $escapedSettings = $settingsJson -replace '"', '\\"'

    $mutationTemplate = @'
mutation { addProjectV2Field(input:{projectId:"__PROJECTID__", name:"__FIELDNAME__", dataType:SINGLE_SELECT, settings:"__SETTINGS__" }) { projectV2Field { id } } }
'@
    $mutation = $mutationTemplate -replace '__PROJECTID__', $projectId -replace '__FIELDNAME__', $fieldName -replace '__SETTINGS__', $escapedSettings

    $res = gh api graphql -f query="$mutation" 2>&1
    if ($LASTEXITCODE -ne 0) { Write-Host ("Failed to add select field {0}: {1}" -f $fieldName, $res) -ForegroundColor Red } else { Write-Host ("Added/updated select field: {0}" -f $fieldName) }
}

# 5) Add fields (best-effort). If GraphQL schema changed, mutations may fail.
Write-Host "Creating fields (best-effort). If any mutation fails, review the project in the web UI: https://github.com/$RepoOwner/$RepoName/projects"

# Status
Add-SelectField $projectId "Status" @("Backlog", "Planning", "Ready", "In Development", "In Testing", "Done", "Blocked")
# Priority
Add-SelectField $projectId "Priority" @("Critical", "High", "Medium", "Low")
# Type
Add-SelectField $projectId "Type" @("Epic", "Story", "Task", "Bug", "Documentation")

# Estimate (NUMBER)
$mutationNumTemplate = @'
mutation { addProjectV2Field(input:{projectId:"__PROJECTID__", name:"Estimate", dataType:NUMBER }) { projectV2Field { id } } }
'@
$mutationNum = $mutationNumTemplate -replace '__PROJECTID__', $projectId
$respNum = gh api graphql -f query="$mutationNum" 2>&1
if ($LASTEXITCODE -ne 0) { Write-Host "Estimate (NUMBER) field creation may have failed: $respNum" -ForegroundColor Yellow } else { Write-Host "Added Estimate (NUMBER) field" }

# Owner (SINGLE_LINE_TEXT)
$mutationTextTemplate = @'
mutation { addProjectV2Field(input:{projectId:"__PROJECTID__", name:"Owner", dataType:SINGLE_LINE_TEXT }) { projectV2Field { id } } }
'@
$mutationText = $mutationTextTemplate -replace '__PROJECTID__', $projectId
$respText = gh api graphql -f query="$mutationText" 2>&1
if ($LASTEXITCODE -ne 0) { Write-Host "Owner (text) field creation may have failed: $respText" -ForegroundColor Yellow } else { Write-Host "Added Owner (Text) field" }

# Sprint (TEXT)
$mutationSprintTemplate = @'
mutation { addProjectV2Field(input:{projectId:"__PROJECTID__", name:"Sprint", dataType:SINGLE_LINE_TEXT }) { projectV2Field { id } } }
'@
$mutationSprint = $mutationSprintTemplate -replace '__PROJECTID__', $projectId
$respSprint = gh api graphql -f query="$mutationSprint" 2>&1
if ($LASTEXITCODE -ne 0) { Write-Host "Sprint field may have failed: $respSprint" -ForegroundColor Yellow } else { Write-Host "Added Sprint (Text) field" }

# Due Date (DATE)
$mutationDateTemplate = @'
mutation { addProjectV2Field(input:{projectId:"__PROJECTID__", name:"Due Date", dataType:DATE }) { projectV2Field { id } } }
'@
$mutationDate = $mutationDateTemplate -replace '__PROJECTID__', $projectId
$respDate = gh api graphql -f query="$mutationDate" 2>&1
if ($LASTEXITCODE -ne 0) { Write-Host "Due Date field creation may have failed: $respDate" -ForegroundColor Yellow } else { Write-Host "Added Due Date" }

Write-Host "Done. Open the project page to review fields and adjust options:
https://github.com/$RepoOwner/$RepoName/projects" -ForegroundColor Green
