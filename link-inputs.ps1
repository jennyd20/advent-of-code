# link-inputs.ps1
# Creates directory junctions from <year>\input -> inputs-repo\<year>

$privateRepo = Join-Path $PSScriptRoot "inputs-repo"

if (-not (Test-Path $privateRepo)) {
    Write-Error "Private repo not found at '$privateRepo'. Clone it into 'inputs-repo' first."
    exit 1
}

Get-ChildItem -Path $privateRepo -Directory | Where-Object { $_.Name -match '^\d{4}$' } | ForEach-Object {
    $year = $_.Name
    $targetPath = $_.FullName
    $yearFolder = Join-Path $PSScriptRoot $year
    $junctionPath = Join-Path $yearFolder "input"

    # Ensure the year folder exists in the public repo
    if (-not (Test-Path $yearFolder)) {
        New-Item -ItemType Directory -Path $yearFolder | Out-Null
    }

    # Skip if the junction or folder already exists
    if (Test-Path $junctionPath) {
        Write-Host "Skipped $year\input (already exists)" -ForegroundColor DarkGray
    } else {
        New-Item -ItemType Junction -Path $junctionPath -Target $targetPath | Out-Null
        Write-Host "Linked $year\input -> inputs-repo\$year" -ForegroundColor Green
    }
}
