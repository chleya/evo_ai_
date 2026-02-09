# Create GitHub repositories and push remaining projects
$ProjectsDir = "F:\skill"
$GitHubUser = "chleya"

# Get failed projects from status file
$statusPath = Join-Path $ProjectsDir "GITHUB_UPLOAD_STATUS.md"

# Read failed projects
$failedProjects = @(
    "bio-evo-cognitive-agi",
    "bio-sel", 
    "consciousness-like",
    "creative-evo-ai",
    "ecosystem-evo-ai",
    "goal-evolution",
    "level2-meta",
    "meta-evo-ai",
    "multi-evo-ai",
    "open-world-evo-ai",
    "physical-agi",
    "super-agi",
    "true-agi",
    "unified-agi"
)

Write-Host "=== Creating GitHub repositories and pushing ===" -ForegroundColor Green
Write-Host ""

# GitHub API to create repo (requires token)
$Token = $env:GITHUB_TOKEN

if ([string]::IsNullOrEmpty($Token)) {
    Write-Host "[!] GITHUB_TOKEN not set" -ForegroundColor Yellow
    Write-Host "[!] Will try to create repos manually via GitHub web interface..." -ForegroundColor Yellow
    Write-Host ""
    
    foreach ($project in $failedProjects) {
        Write-Host "Please create repository: https://github.com/new/$project"
    }
    
    Write-Host ""
    Write-Host "After creating repos, run: git push -u origin master" -ForegroundColor Green
    exit
}

# Create repos and push
$Headers = @{
    "Authorization" = "token $Token"
    "Accept" = "application/vnd.github.v3+json"
}

$created = 0
$failed = 0

foreach ($project in $failedProjects) {
    $projectPath = Join-Path $ProjectsDir $project
    Write-Host "Processing: $project"
    
    # Check if repo already exists
    $checkUrl = "https://api.github.com/repos/$GitHubUser/$project"
    try {
        $checkResponse = Invoke-RestMethod -Uri $checkUrl -Method Get -Headers $Headers -ErrorAction SilentlyContinue
        Write-Host "  -> Repository already exists"
        $repoExists = $true
    }
    catch {
        $repoExists = $false
    }
    
    # Create repo if doesn't exist
    if (-not $repoExists) {
        Write-Host "  -> Creating repository..."
        $Body = @{
            "name" = $project
            "private" = $false
            "description" = "Auto-created repository for $project"
        } | ConvertTo-Json
        
        try {
            $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $Headers -Body $Body
            Write-Host "  -> Created: $($response.html_url)"
            Start-Sleep -Seconds 3
        }
        catch {
            Write-Host "  [X] Failed to create: $_" -ForegroundColor Red
            $failed++
            continue
        }
    }
    
    # Get branch name
    $branch = git -C $projectPath rev-parse --abbrev-ref HEAD 2>&1
    if ([string]::IsNullOrEmpty($branch)) { $branch = "master" }
    
    # Push
    Write-Host "  -> Pushing (branch: $branch)..."
    $pushResult = git -C $projectPath push -u origin $branch 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] Success!" -ForegroundColor Green
        $created++
    }
    else {
        Write-Host "  [X] Failed: $pushResult" -ForegroundColor Red
        $failed++
    }
}

Write-Host ""
Write-Host "=== Summary ===" -ForegroundColor Green
Write-Host "Created/Updated: $created"
Write-Host "Failed: $failed"
