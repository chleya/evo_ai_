# Batch upload projects to GitHub with repository creation
$ProjectsDir = "F:\skill"
$GitHubUser = "chleya"
$Date = Get-Date -Format "yyyy-MM-dd"

# GitHub token (for API access)
$Token = $env:GITHUB_TOKEN
if ([string]::IsNullOrEmpty($Token)) {
    Write-Host "[!] Warning: GITHUB_TOKEN not set. Will try to push without creating repos." -ForegroundColor Yellow
    Write-Host "[!] If repos don't exist, push will fail." -ForegroundColor Yellow
}

$results = @()

Write-Host "=== Starting batch upload to GitHub ===" -ForegroundColor Green
Write-Host "GitHub User: $GitHubUser"
Write-Host "Time: $Date"
Write-Host ""

# Get all project directories
$projects = Get-ChildItem -Path $ProjectsDir -Directory | Where-Object { $_.Name -notin @('.git', '__pycache__') } | Sort-Object Name
Write-Host "Found $($projects.Count) projects`n"

function Create-GitHubRepo {
    param([string]$RepoName)
    
    $repoUrl = "https://github.com/$GitHubUser/$RepoName.git"
    
    # Try to push - GitHub will auto-create repo if it doesn't exist
    $pushResult = git -C $projectPath push -u origin $branch 2>&1
    
    # Check if push failed due to missing repo
    if ($pushResult -match "Repository not found") {
        Write-Host "  -> Repository not found, creating..."
        
        if ([string]::IsNullOrEmpty($Token)) {
            Write-Host "  [!] Need GITHUB_TOKEN to create repository automatically" -ForegroundColor Yellow
            Write-Host "  [!] Please create repository manually at: https://github.com/new/$RepoName" -ForegroundColor Yellow
            return $false
        }
        
        # Create repo via GitHub API
        $Headers = @{
            "Authorization" = "token $Token"
            "Accept" = "application/vnd.github.v3+json"
        }
        
        $Body = @{
            "name" = $RepoName
            "private" = $false
        } | ConvertTo-Json
        
        try {
            $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $Headers -Body $Body
            Write-Host "  -> Repository created: $($response.html_url)"
            
            # Retry push
            Start-Sleep -Seconds 2
            $pushResult = git -C $projectPath push -u origin $branch 2>&1
            return $LASTEXITCODE -eq 0
        }
        catch {
            Write-Host "  [X] Failed to create repo: $_" -ForegroundColor Red
            return $false
        }
    }
    
    return $true
}

foreach ($project in $projects) {
    $projectName = $project.Name
    $projectPath = $project.FullName
    $repoUrl = "https://github.com/$GitHubUser/$projectName.git"
    
    Write-Host ("=" * 60)
    Write-Host "Processing: $projectName"
    Write-Host "Path: $projectPath"
    
    $status = "Pending"
    $resultUrl = "-"
    
    try {
        # Check if it's a git repository
        $gitDir = Join-Path $projectPath ".git"
        $isGitRepo = Test-Path $gitDir
        
        if (-not $isGitRepo) {
            # Initialize new repository
            Write-Host "-> Initializing new repository..."
            git init $projectPath 2>&1
            
            # Create .gitignore
            $gitignorePath = Join-Path $projectPath ".gitignore"
            if (-not (Test-Path $gitignorePath)) {
                Set-Content -Path $gitignorePath -Value "__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so
*.egg
*.egg-info/
dist/
build/
.venv/
venv/
env/
.DS_Store
*.log" -Encoding UTF8
                Write-Host "  -> Created .gitignore"
            }
        }
        
        # Check for remote origin
        $remoteInfo = git -C $projectPath remote -v 2>&1
        if ($remoteInfo -match "origin") {
            Write-Host "  Remote origin exists"
        } else {
            Write-Host "-> Adding remote origin..."
            git -C $projectPath remote add origin $repoUrl
        }
        
        # Add all files
        Write-Host "-> Adding files..."
        git -C $projectPath add -A
        
        # Check for existing commits
        $hasCommit = git -C $projectPath log --oneline -1 2>&1
        if ([string]::IsNullOrEmpty($hasCommit)) {
            # Create initial commit
            $commitMsg = "Initial commit: $projectName ($Date)"
            Write-Host "-> Creating commit: $commitMsg"
            
            # Set user info
            git -C $projectPath config user.email "chleya@github.com"
            git -C $projectPath config user.name "chleya"
            
            $commitResult = git -C $projectPath commit -m $commitMsg 2>&1
            if ($LASTEXITCODE -ne 0) {
                Write-Host "  [X] git commit failed" -ForegroundColor Red
                Write-Host "     Details: $commitResult" -ForegroundColor Gray
                $status = "Commit failed"
            }
        } else {
            Write-Host "  Existing commit: $hasCommit"
        }
        
        # Get current branch name
        $branch = git -C $projectPath rev-parse --abbrev-ref HEAD 2>&1
        if ([string]::IsNullOrEmpty($branch)) { $branch = "master" }
        Write-Host "  Current branch: $branch"
        
        if ($status -ne "Commit failed") {
            # Push to GitHub
            Write-Host "-> Pushing to GitHub (branch: $branch)..."
            
            $pushResult = git -C $projectPath push -u origin $branch 2>&1
            $pushSuccess = $LASTEXITCODE -eq 0
            
            if (-not $pushSuccess) {
                if ($pushResult -match "Updates were rejected|non-fast-forward") {
                    Write-Host "  -> Using force push..."
                    $pushResult = git -C $projectPath push -u origin $branch --force 2>&1
                    $pushSuccess = $LASTEXITCODE -eq 0
                }
                elseif ($pushResult -match "Repository not found") {
                    # Try to create repo via API
                    Write-Host "  -> Repository not found, attempting to create..."
                    
                    if ([string]::IsNullOrEmpty($Token)) {
                        Write-Host "  [!] GITHUB_TOKEN required to create repository" -ForegroundColor Yellow
                        Write-Host "  [!] Please create repo manually at: https://github.com/new/$projectName" -ForegroundColor Yellow
                    }
                    else {
                        $Headers = @{
                            "Authorization" = "token $Token"
                            "Accept" = "application/vnd.github.v3+json"
                        }
                        
                        $Body = @{
                            "name" = $projectName
                            "private" = $false
                            "description" = "Auto-created repository for $projectName"
                        } | ConvertTo-Json
                        
                        try {
                            $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" -Method Post -Headers $Headers -Body $Body
                            Write-Host "  -> Repository created: $($response.html_url)"
                            Start-Sleep -Seconds 3
                            
                            # Retry push
                            $pushResult = git -C $projectPath push -u origin $branch 2>&1
                            $pushSuccess = $LASTEXITCODE -eq 0
                        }
                        catch {
                            Write-Host "  [X] Failed to create repo: $_" -ForegroundColor Red
                        }
                    }
                }
            }
            
            if ($pushSuccess) {
                Write-Host "  [OK] Push successful!" -ForegroundColor Green
                $status = "Uploaded"
                $resultUrl = "github.com/$GitHubUser/$projectName"
            } else {
                Write-Host "  [X] Push failed" -ForegroundColor Red
                Write-Host "     Details: $pushResult" -ForegroundColor Gray
                $status = "Push failed"
            }
        }
    }
    catch {
        Write-Host "  [X] Error: $_" -ForegroundColor Red
        $status = "Error"
    }
    
    $results += [PSCustomObject]@{
        Project = $projectName
        Status = $status
        URL = $resultUrl
    }
}

# Generate report
Write-Host ""
Write-Host ("=" * 60)
Write-Host "== Generating report..." -ForegroundColor Yellow

$successCount = ($results | Where-Object { $_.Status -eq "Uploaded" }).Count
$failureCount = ($results | Where-Object { $_.Status -match "failed|Error" }).Count
$pendingCount = ($results | Where-Object { $_.Status -eq "Pending" }).Count

$report = @"
# GitHub Upload Status

**Generated**: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
**GitHub User**: $GitHubUser

## Summary

- **Total**: $($results.Count) projects
- **Success**: $successCount
- **Failed**: $failureCount
- **Pending**: $pendingCount

## Details

| Project | Status | URL |
|---------|--------|-----|
"@

foreach ($r in $results | Sort-Object Project) {
    $emoji = if ($r.Status -eq "Uploaded") { "OK" } elseif ($r.Status -match "failed|Error") { "X" } else { "..." }
    $report += "`n| $($r.Project) | $emoji $($r.Status) | $($r.URL) |"
}

# Save report
$reportPath = Join-Path $ProjectsDir "GITHUB_UPLOAD_STATUS.md"
$report | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host ""
Write-Host "[OK] Report saved to: $reportPath" -ForegroundColor Green
Write-Host ""
Write-Host ("=" * 60)
Write-Host "== Done!" -ForegroundColor Green
