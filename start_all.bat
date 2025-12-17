@echo off
echo ============================================================
echo Starting BFSI Bot - Backend and Frontend
echo ============================================================
echo.

REM Start backend in a new window
echo [INFO] Starting backend server...
start "BFSI Bot Backend" cmd /k start_backend.bat

REM Wait a moment for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend in a new window
echo [INFO] Starting frontend server...
start "BFSI Bot Frontend" cmd /k start_frontend.bat

echo.
echo ============================================================
echo Both servers are starting in separate windows
echo ============================================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
echo.
echo Close the windows or press Ctrl+C in each window to stop
echo.
pause

