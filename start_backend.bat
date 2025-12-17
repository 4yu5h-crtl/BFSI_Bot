@echo off
echo ============================================================
echo Starting BFSI Bot Backend Server
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if virtual environment exists and activate it if present
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Initialize database and start server
echo.
echo [INFO] Starting backend server on http://localhost:8000
echo [INFO] API Documentation: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

python start.py

pause

