@echo off
REM Gmail Watcher - Silver Tier
REM Monitors Gmail inbox and creates action files

cd /d "%~dp0"

echo ================================================
echo Gmail Watcher - Silver Tier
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

REM Check if credentials exist
if not exist "credentials\credentials.json" (
    echo ERROR: credentials.json not found!
    echo Please download from Google Cloud Console
    echo and save to: %CD%\credentials\credentials.json
    pause
    exit /b 1
)

REM Check if token exists, if not run auth
if not exist "credentials\token.json" (
    echo Running Gmail authentication...
    python gmail_auth.py
    if errorlevel 1 (
        echo Authentication failed!
        pause
        exit /b 1
    )
)

echo.
echo Starting Gmail Watcher...
echo Press Ctrl+C to stop
echo.

REM Run the watcher
python gmail_watcher.py

pause
