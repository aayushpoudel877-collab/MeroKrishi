<#
.SYNOPSIS
    Run MeroKrishi locally on Windows without Docker.

.DESCRIPTION
    Requires Python 3.11+, Node.js 20+ and a running PostgreSQL 16 server whose
    database and role match MEROKRISHI_DATABASE_URL in .env.
    On first run it creates the Python virtual environment, installs
    dependencies, trains the models and builds the React frontend. Every run
    applies pending migrations, imports the bundled prices (idempotent) and
    serves the dashboard and API at http://127.0.0.1:8000.

.PARAMETER Dev
    Also install development dependencies (pytest, ruff).
#>
param([switch]$Dev)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend'
$python = Join-Path $backend '.venv\Scripts\python.exe'

function Invoke-Step([string]$Label, [scriptblock]$Action) {
    Write-Host "==> $Label" -ForegroundColor Cyan
    & $Action
    if ($LASTEXITCODE -ne 0) { throw "$Label failed (exit code $LASTEXITCODE)" }
}

# Load .env into this process so every tool (alembic, scripts, uvicorn) sees the same settings.
$envFile = Join-Path $root '.env'
if (-not (Test-Path $envFile)) {
    throw "Missing .env. Copy .env.example to .env and set a private MEROKRISHI_JWT_SECRET (32+ bytes)."
}
foreach ($line in Get-Content $envFile) {
    if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$') {
        Set-Item -Path "Env:$($Matches[1])" -Value $Matches[2]
    }
}

if (-not (Test-Path $python)) {
    Invoke-Step 'Creating Python virtual environment' { python -m venv (Join-Path $backend '.venv') }
}
$requirements = if ($Dev) { 'requirements-dev.txt' } else { 'requirements.txt' }
Invoke-Step "Installing Python dependencies ($requirements)" {
    & $python -m pip install --quiet --disable-pip-version-check -r (Join-Path $backend $requirements)
}

Push-Location $backend
try {
    Invoke-Step 'Checking JWT secret' { & $python -c 'from app.core.security import get_jwt_secret; get_jwt_secret()' }
    Invoke-Step 'Applying database migrations' { & $python -m alembic upgrade head }
    if (-not (Test-Path 'artifacts\crop_recommendation.joblib')) {
        Invoke-Step 'Training crop recommendation model' { & $python -m scripts.train_crop_model }
    }
    if (-not (Test-Path 'artifacts\price_forecasts')) {
        Invoke-Step 'Training price forecasting models' { & $python -m scripts.train_price_models }
    }
    Invoke-Step 'Importing bundled Kalimati prices' { & $python -m scripts.seed_demo_prices }
}
finally { Pop-Location }

Push-Location $frontend
try {
    if (-not (Test-Path 'node_modules')) {
        Invoke-Step 'Installing frontend dependencies' { npm install --no-audit --no-fund }
    }
    Invoke-Step 'Building frontend' { npm run build }
}
finally { Pop-Location }

$env:MEROKRISHI_FRONTEND_DIR = Join-Path $frontend 'dist'
Write-Host "==> MeroKrishi running at http://127.0.0.1:8000  (API docs: /api/v1/docs). Press Ctrl+C to stop." -ForegroundColor Green
Push-Location $backend
try { & $python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 }
finally { Pop-Location }
