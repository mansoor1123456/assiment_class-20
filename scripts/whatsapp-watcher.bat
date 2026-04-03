@echo off
REM WhatsApp Watcher - Silver Tier
REM Monitors WhatsApp Web for messages

cd /d "%~dp0"

echo ================================================
echo WhatsApp Watcher - Silver Tier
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

echo.
echo Starting WhatsApp Watcher...
echo Note: First run requires QR code scan
echo Press Ctrl+C to stop
echo.

REM Run the watcher
python whatsapp_watcher.py

pause
