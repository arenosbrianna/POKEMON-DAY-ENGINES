# Pokemon Engines - Start All Services (Windows PowerShell)
# This script installs dependencies and starts both backend and frontend servers

param(
    [switch]$NoInstall = $false,
    [switch]$NoOpen = $false
)

$ErrorActionPreference = "Stop"
$currentDir = Get-Location

Write-Host "╔════════════════════════════════════════╗" -ForegroundColor Yellow
Write-Host "║   Pokemon Engines - Startup Script    ║" -ForegroundColor Yellow
Write-Host "╚════════════════════════════════════════╝" -ForegroundColor Yellow
Write-Host ""

# Check if Python is installed
Write-Host "Checking Python..." -ForegroundColor Cyan
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "✗ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Check if Node.js is installed
Write-Host "Checking Node.js..." -ForegroundColor Cyan
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js found: $nodeVersion" -ForegroundColor Green
}
catch {
    Write-Host "✗ Node.js not found. Please install Node.js 16+" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Install backend dependencies
if (-not $NoInstall) {
    Write-Host "Installing backend dependencies..." -ForegroundColor Cyan
    try {
        pip install -r requirements.txt
        Write-Host "✓ Backend dependencies installed" -ForegroundColor Green
    }
    catch {
        Write-Host "✗ Failed to install backend dependencies" -ForegroundColor Red
        exit 1
    }

    Write-Host ""

    # Install frontend dependencies
    Write-Host "Installing frontend dependencies..." -ForegroundColor Cyan
    try {
        Set-Location frontend
        npm install
        Set-Location ..
        Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green
    }
    catch {
        Write-Host "✗ Failed to install frontend dependencies" -ForegroundColor Red
        exit 1
    }

    Write-Host ""
}

# Start backend in a new window
Write-Host "Starting backend server..." -ForegroundColor Cyan
$backendScript = @"
cd "$currentDir"
python api_server.py
pause
"@

$backendFile = [System.IO.Path]::GetTempFileName() + ".ps1"
$backendScript | Out-File -FilePath $backendFile -Encoding UTF8
Start-Process powershell -ArgumentList "-NoExit -File `"$backendFile`"" -WindowStyle Normal

Write-Host "✓ Backend server started (running on http://localhost:8000)" -ForegroundColor Green
Start-Sleep -Seconds 2

# Start frontend in a new window
Write-Host "Starting frontend server..." -ForegroundColor Cyan
$frontendScript = @"
cd "$currentDir\frontend"
npm run dev
pause
"@

$frontendFile = [System.IO.Path]::GetTempFileName() + ".ps1"
$frontendScript | Out-File -FilePath $frontendFile -Encoding UTF8
Start-Process powershell -ArgumentList "-NoExit -File `"$frontendFile`"" -WindowStyle Normal

Write-Host "✓ Frontend server started (running on http://localhost:3000)" -ForegroundColor Green

Write-Host ""
Write-Host "╔════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║        Services Started Successfully   ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "🎮 Backend API:   http://localhost:8000" -ForegroundColor Cyan
Write-Host "🎮 Frontend:      http://localhost:3000" -ForegroundColor Cyan
Write-Host "📚 API Docs:      http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C in either window to stop the services" -ForegroundColor Yellow
Write-Host ""

# Open in browser if requested
if (-not $NoOpen) {
    Start-Sleep -Seconds 3
    Write-Host "Opening browser..." -ForegroundColor Cyan
    Start-Process "http://localhost:3000"
}

# Keep this window open
Read-Host "Press Enter to exit"
