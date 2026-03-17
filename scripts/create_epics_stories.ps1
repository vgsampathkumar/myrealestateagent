#!/usr/bin/env pwsh
# Create a set of Epics and Stories in a Projects v2 project using gh
# Usage (from repo root):
#   pwsh -ExecutionPolicy Bypass -File .\scripts\create_epics_stories.ps1

$ghExe = 'C:\Program Files\GitHub CLI\gh.exe'
$owner = 'vgsampathkumar'
$projNum = 2

$items = @(
    @{ title = 'Epic: User Management & Authentication'; type = 'Epic'; priority = 'Critical' }
    @{ title = 'Epic: Property Listings Management'; type = 'Epic'; priority = 'Critical' }
    @{ title = 'Epic: Client Management'; type = 'Epic'; priority = 'High' }
    @{ title = 'Epic: Transactions & Offers'; type = 'Epic'; priority = 'High' }
    @{ title = 'Epic: Dashboard & Analytics'; type = 'Epic'; priority = 'Medium' }
    @{ title = 'Story: User Registration (Email & Password)'; type = 'Story'; priority = 'Critical' }
    @{ title = 'Story: Email Verification'; type = 'Story'; priority = 'Critical' }
    @{ title = 'Story: User Login & Password Reset'; type = 'Story'; priority = 'Critical' }
    @{ title = 'Story: User Profile Management'; type = 'Story'; priority = 'Medium' }
    @{ title = 'Story: Role-Based Access Control'; type = 'Story'; priority = 'High' }
)

foreach ($item in $items) {
    $title = $item.title
    $type = $item.type
    $priority = $item.priority
    Write-Host "Creating: $title"
    $body = "Type: $type`nPriority: $priority"
    $out = & $ghExe project item-create $projNum --owner $owner --title $title --body $body --format json 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Error creating '$title':" -ForegroundColor Red
        Write-Host $out
    }
    else {
        try {
            $obj = $out | ConvertFrom-Json
            Write-Host "Created item id:" $obj.id -ForegroundColor Green
        }
        catch {
            Write-Host "Created (response):" $out -ForegroundColor Yellow
        }
    }
    Start-Sleep -Milliseconds 300
}

Write-Host "Done. Check your project table view to confirm items." -ForegroundColor Cyan
