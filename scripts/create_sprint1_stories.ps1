Param()

# Creates Sprint 1 stories in the Project Roadmap (requires `gh` CLI and auth).

 $projectId = 2
 $Owner = 'vgsampathkumar'

Write-Host "Creating Sprint 1 stories in project id $projectId"

function create-item($title, $body) {
    Write-Host "Creating item: $title"
    & gh project item-create $projectId --owner $Owner --title $title --body $body --format json
}

$bodyDesign = @"
Type: Story
Priority: High
Owner: Senior Developer
Task: Complete `.github/agents/TechnicalDesign.template.md` covering adapters, schema, retries, and testing plan. Submit to Manager for approval before coding.
"@

 $t1 = 'Story: Technical design — Smart Search & API Aggregation'
create-item $t1 $bodyDesign

$bodyZillow = @"
Type: Story
Priority: High
Owner: Senior Developer
Task: Integrate Zillow API to fetch property listings for Apex and Cary, NC. Implement provider adapter and normalization.
"@

 $t2 = 'Story: Integrate Zillow API — Apex & Cary, NC'
create-item $t2 $bodyZillow

$bodyLot = @"
Type: Story
Priority: Medium
Owner: Senior Developer
Task: Implement filter: Lot Size > 0.25 acres. Include normalization from sqft and unit tests.
"@

 $t3 = 'Story: Filter — Lot Size > 0.25 acres'
create-item $t3 $bodyLot

$bodyEast = @"
Type: Story
Priority: Medium
Owner: Senior Developer
Task: Implement keyword-based East-facing filter (metadata + description). Provide tests and examples.
"@

 $t4 = 'Story: Filter — East-facing houses (keyword + metadata)'
create-item $t4 $bodyEast

Write-Host "Done. Review project board to verify items."
