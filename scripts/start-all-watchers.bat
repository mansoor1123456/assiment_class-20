@echo off
REM Start All Watchers - Silver Tier (SAFE VERSION)

cd /d "%~dp0"

echo ================================================
echo Starting Watchers - Silver Tier (Gmail + WhatsApp)
echo ================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found
    pause
    exit /b 1
)

echo Starting watchers...
echo.
echo Active:
echo   - Gmail Watcher
echo   - WhatsApp Watcher
echo   - Approval Watcher
echo   - File System Watcher
echo.
echo Disabled:
echo   - LinkedIn Watcher (Future - Gold Tier)
echo.

REM Start watchers
start "Gmail Watcher" gmail-watcher.bat
timeout /t 2 /nobreak >nul

start "WhatsApp Watcher" whatsapp-watcher.bat
timeout /t 2 /nobreak >nul

start "Approval Watcher" approval-watcher.bat
timeout /t 2 /nobreak >nul

REM LinkedIn disabled for safety
REM start "LinkedIn Watcher" linkedin-watcher.bat

echo Starting File System Watcher...
python watcher.py

pause