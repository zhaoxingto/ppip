param ()

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $repoRoot "backend"

if (-not (Test-Path $backendDir)) {
    Write-Error "Backend directory not found at $backendDir"
    exit 1
}

Set-Location -LiteralPath $backendDir
$activate = Join-Path $backendDir ".venv\Scripts\Activate.ps1"
if (Test-Path $activate) {
    . $activate
} else {
    Write-Warning "Virtual environment not found. Running without activating .venv."
}

python -m uvicorn app.main:app --reload
