@echo off
echo ============================================================
echo Starting BFSI Bot Frontend Server
echo ============================================================
echo.

REM Check if Node.js is available
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

REM Navigate to frontend directory
cd frontend

REM Check if node_modules exists, if not install dependencies
if not exist "node_modules" (
    echo [INFO] Installing frontend dependencies...
    call npm install
    if errorlevel 1 (
        echo [ERROR] Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Start the frontend development server
echo.
echo [INFO] Starting frontend server on http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo.

call npm run dev

pause

