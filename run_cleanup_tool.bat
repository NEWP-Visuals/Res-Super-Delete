@echo off
cd /d "%~dp0"
echo Starting Resolume Layer Cleanup Tool...

REM Kill any existing process on port 8123
echo Cleaning up old processes...
FOR /F "tokens=5" %%a IN ('netstat -aon ^| find ":8123" ^| find "LISTENING"') DO taskkill /F /PID %%a >nul 2>&1
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found! Please install Python 3.10+ and add it to your PATH.
    pause
    exit /b
)

REM Install dependencies (optional, ensures it runs first time)
echo Checking dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install dependencies.
    pause
    exit /b
)

echo.
echo Launching Application...
python -m resoclean.main

if %errorlevel% neq 0 (
    echo.
    echo Application crashed or stopped with an error.
    pause
)
