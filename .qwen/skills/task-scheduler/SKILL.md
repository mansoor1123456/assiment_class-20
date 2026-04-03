---
name: task-scheduler
description: |
  Task scheduling using cron (Linux/Mac) or Task Scheduler (Windows).
  Automates recurring tasks like daily briefings, weekly audits, and periodic
  watcher health checks. Use for scheduled AI Employee operations.
---

# Task Scheduler

Schedule recurring tasks for AI Employee automation.

## Platform Support

| Platform | Scheduler | Setup Script |
|----------|-----------|--------------|
| Windows | Task Scheduler | `setup_windows_scheduler.bat` |
| Linux/Mac | cron | `setup_cron.sh` |

## Scheduled Tasks

| Task | Frequency | Script |
|------|-----------|--------|
| Daily Briefing | 8:00 AM | `daily_briefing.py` |
| Weekly Audit | Sunday 7:00 AM | `weekly_audit.py` |
| Health Check | Every hour | `health_check.py` |
| Process Watchers | Every 5 min | `watcher_monitor.py` |

## Setup (Windows)

### Using Batch File
```bash
cd scripts
setup_windows_scheduler.bat
```

### Manual Task Scheduler
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (daily/hourly)
4. Action: Start a program
5. Program: `python.exe`
6. Arguments: `scripts\daily_briefing.py`
7. Start in: `C:\Q-4\hackathon-0\AI_Employee_Vault`

## Setup (Linux/Mac)

### Using Script
```bash
cd scripts
chmod +x setup_cron.sh
./setup_cron.sh
```

### Manual cron
```bash
crontab -e

# Daily briefing at 8 AM
0 8 * * * cd /path/to/vault && python scripts/daily_briefing.py

# Weekly audit Sunday 7 AM
0 7 * * 0 cd /path/to/vault && python scripts/weekly_audit.py

# Health check every hour
0 * * * * cd /path/to/vault && python scripts/health_check.py
```

## Scripts

| Script | Purpose |
|--------|---------|
| `daily_briefing.py` | Generate morning CEO briefing |
| `weekly_audit.py` | Weekly business audit |
| `health_check.py` | Check watcher health |
| `setup_windows_scheduler.bat` | Windows setup |
| `setup_cron.sh` | Linux/Mac setup |

## Output

Scheduled tasks create files in:
- `Briefings/` - Daily/weekly briefings
- `Logs/scheduler.log` - Execution logs

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Task not running | Check scheduler logs, verify Python path |
| Permission denied | Run as administrator / check cron permissions |
| Python not found | Use full path to python.exe |
