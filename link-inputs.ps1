# link-inputs.ps1
# Migrates any real <year>\input folders into inputs-repo\<year> and links all junctions

$privateRepo = Join-Path $PSScriptRoot "inputs-repo"

if (-not (Test-Path $privateRepo)) {
    Write-Error "Private repo not found at '$privateRepo'. Clone it into 'inputs-repo' first."
    exit 1
}

# Step 1: Migrate any newly created real <year>\input folders into inputs-repo
Get-ChildItem -Path $PSScriptRoot -Directory | Where-Object { $_.Name -match '^\d{4}$' } | ForEach-Object {
    $year = $_.Name
    $localInput = Join-Path $_.FullName "input"
    $targetPath = Join-Path $privateRepo $year

    if ((Test-Path $localInput) -and -not ((Get-Item $localInput).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        Move-Item -Path $localInput -Destination $targetPath
        Write-Host "Moved real folder $year\input -> inputs-repo\$year" -ForegroundColor Cyan
    }
}

# Step 2: Create junctions for every <year> folder inside inputs-repo
Get-ChildItem -Path $privateRepo -Directory | Where-Object { $_.Name -match '^\d{4}$' } | ForEach-Object {
    $year = $_.Name
    $targetPath = $_.FullName
    $yearFolder = Join-Path $PSScriptRoot $year
    $junctionPath = Join-Path $yearFolder "input"

    if (-not (Test-Path $yearFolder)) {
        New-Item -ItemType Directory -Path $yearFolder | Out-Null
    }

    if (Test-Path $junctionPath) {
        Write-Host "Skipped $year\input (already linked)" -ForegroundColor DarkGray
    } else {
        New-Item -ItemType Junction -Path $junctionPath -Target $targetPath | Out-Null
        Write-Host "Linked $year\input -> inputs-repo\$year" -ForegroundColor Green
    }
}
