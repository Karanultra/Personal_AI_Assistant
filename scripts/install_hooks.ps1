# Configure Git to use the repository's versioned hooks directory.
$ErrorActionPreference = "Stop"

git config core.hooksPath .githooks
Write-Host "Configured git core.hooksPath -> .githooks"

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    $py = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $py) {
    Write-Warning "Python was not found on PATH. Git hooks require Python to run."
    exit 1
}

Write-Host "Verified Python: $($py.Source)"
