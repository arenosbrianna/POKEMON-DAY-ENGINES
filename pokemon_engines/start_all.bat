@echo off
REM Pokemon Engines - Start All Services (Windows Batch)
REM This script installs dependencies and starts both backend and frontend servers

setlocal enabledelayedexpansion

echo.
echo ========================================
echo   Pokemon Engines - Startup Script
echo ========================================
echo.

REM Check if Python is installed
echo Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set pythonVersion=%%i
echo [OK] Python found: %pythonVersion%

REM Check if Node.js is installed
echo Checking Node.js...
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js not found. Please install Node.js 16+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('node --version') do set nodeVersion=%%i
echo [OK] Node.js found: %nodeVersion%

echo.

REM Install backend dependencies
echo Installing backend dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install backend dependencies
    pause
    exit /b 1
)
echo [OK] Backend dependencies installed

echo.

REM Install frontend dependencies
echo Installing frontend dependencies...
cd frontend
call npm install
if %errorlevel% neq 0 (
    echo ERROR: Failed to install frontend dependencies
    pause
    exit /b 1
)
cd ..
echo [OK] Frontend dependencies installed

echo.

REM Start backend
echo Starting backend server on http://localhost:8000
start "Pokemon Engines - Backend" cmd /k python api_server.py

timeout /t 2 /nobreak

REM Start frontend
echo Starting frontend server on http://localhost:3000
start "Pokemon Engines - Frontend" cmd /k cd frontend ^& npm run dev

echo.
echo ========================================
echo   Services Started Successfully!
echo ========================================
echo.
echo Backend API:   http://localhost:8000
echo Frontend:      http://localhost:3000
echo API Docs:      http://localhost:8000/docs
echo.

REM Open in browser
timeout /t 3 /nobreak
start http://localhost:3000

pause
