@echo off
REM Approval Watcher - Silver Tier
REM Monitors Pending_Approval folder for approved actions

cd /d "%~dp0"

echo ================================================
echo Approval Watcher - Silver Tier
echo ================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

echo.
echo Starting Approval Watcher...
echo Monitors Pending_Approval folder
echo Press Ctrl+C to stop
echo.

REM Run the watcher
python approval_watcher.py

pause
