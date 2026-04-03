@echo off
REM Windows Task Scheduler Setup - Silver Tier
REM Creates scheduled tasks for AI Employee

echo ================================================
echo Windows Task Scheduler Setup
echo ================================================
echo.

REM Get the script directory
set SCRIPT_DIR=%~dp0
set VAULT_DIR=%SCRIPT_DIR%..

REM Get Python path
where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found in PATH
    pause
    exit /b 1
)

for /f "delims=" %%i in ('where python') do set PYTHON=%%i
echo Using Python: %PYTHON%
echo.

echo Creating scheduled tasks...
echo.

REM Daily Briefing - 8:00 AM every day
schtasks /Create /TN "AI_Employee_Daily_Briefing" /TR "\"%PYTHON%\" \"%VAULT_DIR%\scripts\daily_briefing.py\"" /SC DAILY /ST 08:00 /RL HIGHEST /F
echo [✓] Daily Briefing - 8:00 AM

REM Health Check - Every hour
schtasks /Create /TN "AI_Employee_Health_Check" /TR "\"%PYTHON%\" \"%VAULT_DIR%\scripts\health_check.py\"" /SC HOURLY /MO 1 /RL HIGHEST /F
echo [✓] Health Check - Every hour

REM Weekly Audit - Sunday 7:00 AM
schtasks /Create /TN "AI_Employee_Weekly_Audit" /TR "\"%PYTHON%\" \"%VAULT_DIR%\scripts\weekly_audit.py\"" /SC WEEKLY /D SUN /ST 07:00 /RL HIGHEST /F
echo [✓] Weekly Audit - Sunday 7:00 AM

echo.
echo ================================================
echo Setup Complete!
echo ================================================
echo.
echo To view tasks: taskschd.msc
echo To remove tasks: schtasks /Delete /TN "TASK_NAME" /F
echo.

pause
