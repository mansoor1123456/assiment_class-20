#!/usr/bin/env python3
"""
Health Check - Silver Tier
Checks if all watchers and processes are running.
"""

import os
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta

# Configuration
VAULT_PATH = Path(__file__).parent.parent
LOGS_FOLDER = VAULT_PATH / "Logs"
LOG_FILE = LOGS_FOLDER / "health_check.log"
STATUS_FILE = VAULT_PATH / "scripts" / "health_status.json"

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def check_watcher_health(watcher_name: str, max_age_minutes: int = 30) -> dict:
    """Check if watcher has logged recently."""
    log_file = LOGS_FOLDER / f"{watcher_name}.log"

    if not log_file.exists():
        return {"status": "missing", "message": f"Log file not found: {log_file}"}

    try:
        mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
        age = datetime.now() - mtime

        if age > timedelta(minutes=max_age_minutes):
            return {
                "status": "stale",
                "message": f"Last update: {age.seconds // 60} minutes ago",
                "last_update": mtime.isoformat()
            }

        return {
            "status": "healthy",
            "message": f"Last update: {age.seconds // 60} seconds ago",
            "last_update": mtime.isoformat()
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}


def check_folder_health() -> dict:
    """Check folder structure."""
    required_folders = [
        "Inbox", "Needs_Action", "In_Progress", "Done",
        "Logs", "Plans", "Pending_Approval", "Approved", "Rejected"
    ]

    status = {"missing": [], "exists": []}

    for folder in required_folders:
        folder_path = VAULT_PATH / folder
        if folder_path.exists():
            status["exists"].append(folder)
        else:
            status["missing"].append(folder)

    return status


def run_health_check() -> dict:
    """Run complete health check."""
    results = {
        "timestamp": datetime.now().isoformat(),
        "watchers": {},
        "folders": check_folder_health(),
        "overall": "healthy"
    }

    # Check watchers
    watchers = ["gmail_watcher", "whatsapp_watcher", "approval_watcher", "watcher"]
    for watcher in watchers:
        results["watchers"][watcher] = check_watcher_health(watcher)

    # Determine overall status
    for watcher, status in results["watchers"].items():
        if status["status"] in ["stale", "missing", "error"]:
            results["overall"] = "degraded"
            logger.warning(f"Watcher {watcher}: {status['status']}")

    # Save status
    with open(STATUS_FILE, "w") as f:
        json.dump(results, f, indent=2)

    return results


def main():
    logger.info("=" * 50)
    logger.info("Health Check - Silver Tier")
    logger.info("=" * 50)

    results = run_health_check()

    print(f"\nOverall Status: {results['overall'].upper()}")
    print(f"Timestamp: {results['timestamp']}")
    print()

    print("Watchers:")
    for watcher, status in results["watchers"].items():
        icon = "✓" if status["status"] == "healthy" else "✗"
        print(f"  {icon} {watcher}: {status['status']} - {status['message']}")

    print()
    print("Folders:")
    if results["folders"]["missing"]:
        print(f"  Missing: {', '.join(results['folders']['missing'])}")
    else:
        print("  All folders present ✓")

    logger.info(f"Health check complete: {results['overall']}")


if __name__ == "__main__":
    main()
