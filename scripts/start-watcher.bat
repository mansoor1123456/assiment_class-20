@echo off
REM Start the Obsidian Vault Watcher
REM Bronze Tier - Personal AI Employee

cd /d "%~dp0"

echo ================================================
echo Obsidian Vault Watcher - Bronze Tier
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

REM Install dependencies if needed
echo Checking dependencies...
pip install -r requirements.txt -q

echo.
echo Starting watcher...
echo Press Ctrl+C to stop
echo.

REM Run the watcher
python watcher.py

pause
