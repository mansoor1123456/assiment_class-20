@echo off
REM Stop the Obsidian Vault Watcher

echo Stopping watcher...
taskkill /F /FI "WINDOWTITLE eq Obsidian Vault Watcher*" 2>nul
taskkill /F /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq *watcher.py*" 2>nul

echo Watcher stopped.
