@echo off
REM LinkedIn Watcher - Silver Tier
REM Monitors LinkedIn for messages and notifications

cd /d "%~dp0"

echo ================================================
echo LinkedIn Watcher - Silver Tier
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

REM Check if Playwright is installed
python -c "import playwright" >nul 2>&1
if errorlevel 1 (
    echo Installing Playwright...
    pip install playwright
    playwright install chromium
)

REM Check if session exists
if not exist "linkedin_session" (
    echo No LinkedIn session found!
    echo Running LinkedIn login...
    python linkedin_login.py
    if errorlevel 1 (
        echo Login failed!
        pause
        exit /b 1
    )
)

echo.
echo Starting LinkedIn Watcher...
echo Checks every 5 minutes for new messages
echo Press Ctrl+C to stop
echo.

REM Run the watcher
python linkedin_watcher.py

pause
