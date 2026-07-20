# Living Software App Platform Startup Script
# Run this PowerShell script to launch the whole platform services locally.

$ErrorActionPreference = "Stop"

# Resolve directories
$PSScriptRoot = Split-Path -Parent -Path $MyInvocation.MyCommand.Definition
$WorkspaceRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Write-Host "Workspace root resolved to: $WorkspaceRoot" -ForegroundColor Cyan

# 1. Verify Virtualenv
$VenvPython = Join-Path $WorkspaceRoot "backend\venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "Warning: backend virtual environment not found at backend\venv. Trying default python..." -ForegroundColor Yellow
    $VenvPython = "python"
}

# 2. Database Initialization
Write-Host "Running Database Migrations/Seeds..." -ForegroundColor Green
Start-Process -FilePath $VenvPython -ArgumentList "backend/app/db/init_db.py" -WorkingDirectory $WorkspaceRoot -NoNewWindow -Wait

# 3. Launch Backend API (Uvicorn)
Write-Host "Starting FastAPI Engine API on port 3001..." -ForegroundColor Green
$BackendProcess = Start-Process -FilePath $VenvPython -ArgumentList "-m uvicorn backend.app.main:app --host 0.0.0.0 --port 3001 --reload" -WorkingDirectory $WorkspaceRoot -PassThru -NoNewWindow

# 4. Launch Next.js Frontend Dev Server
Write-Host "Starting Next.js Frontend Dashboard on port 3000..." -ForegroundColor Green
$FrontendProcess = Start-Process -FilePath "npm" -ArgumentList "run dev" -WorkingDirectory (Join-Path $WorkspaceRoot "frontend") -PassThru -NoNewWindow

# 5. Launch Telemetry Simulator
Write-Host "Waiting 5 seconds for backend server to initialize..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

Write-Host "Starting Telemetry Event Mock Generator..." -ForegroundColor Green
$TelemetryProcess = Start-Process -FilePath $VenvPython -ArgumentList "scripts/simulate_telemetry.py" -WorkingDirectory $WorkspaceRoot -PassThru -NoNewWindow

Write-Host "--------------------------------------------------------" -ForegroundColor Cyan
Write-Host "Living Software Platform Started successfully!" -ForegroundColor Indigo
Write-Host "Dashboard Console: http://localhost:3000" -ForegroundColor Yellow
Write-Host "FastAPI Engine API: http://localhost:3001/docs" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to terminate all services..." -ForegroundColor Cyan
Write-Host "--------------------------------------------------------" -ForegroundColor Cyan

try {
    # Keep script alive until interrupted
    while ($true) {
        Start-Sleep -Seconds 1
    }
}
finally {
    Write-Host "Shutting down platform processes..." -ForegroundColor Red
    Stop-Process -Id $BackendProcess.Id -Force -ErrorAction SilentlyContinue
    Stop-Process -Id $FrontendProcess.Id -Force -ErrorAction SilentlyContinue
    Stop-Process -Id $TelemetryProcess.Id -Force -ErrorAction SilentlyContinue
}
