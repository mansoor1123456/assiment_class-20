#!/bin/bash
# Linux/Mac cron setup - Silver Tier

echo "=============================================="
echo "Cron Job Setup - AI Employee"
echo "=============================================="
echo

VAULT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON=$(which python3 || which python)

if [ -z "$PYTHON" ]; then
    echo "ERROR: Python not found"
    exit 1
fi

echo "Using Python: $PYTHON"
echo "Vault Directory: $VAULT_DIR"
echo

# Create cron entries
CRON_ENTRIES="# AI Employee Scheduled Tasks
# Daily Briefing - 8:00 AM
0 8 * * * cd $VAULT_DIR && $PYTHON scripts/daily_briefing.py >> $VAULT_DIR/Logs/scheduler.log 2>&1

# Weekly Audit - Sunday 7:00 AM  
0 7 * * 0 cd $VAULT_DIR && $PYTHON scripts/weekly_audit.py >> $VAULT_DIR/Logs/scheduler.log 2>&1

# Health Check - Every hour
0 * * * * cd $VAULT_DIR && $PYTHON scripts/health_check.py >> $VAULT_DIR/Logs/scheduler.log 2>&1
"

# Add to crontab
(crontab -l 2>/dev/null | grep -v "AI Employee"; echo "$CRON_ENTRIES") | crontab -

echo "✓ Cron jobs installed"
echo
echo "To view: crontab -l"
echo "To remove: crontab -e (delete AI Employee entries)"
echo
