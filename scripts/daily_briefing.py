#!/usr/bin/env python3
"""
Daily Briefing Generator - Silver Tier
Generates Monday Morning CEO Briefing from vault data.
"""

import json
import logging
from pathlib import Path
from datetime import datetime, timedelta

# Configuration
VAULT_PATH = Path(__file__).parent.parent
DONE_FOLDER = VAULT_PATH / "Done"
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
BRIEFINGS_FOLDER = VAULT_PATH / "Briefings"
LOG_FILE = VAULT_PATH / "Logs" / "scheduler.log"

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


def read_task_metadata(filepath: Path) -> dict:
    """Read YAML frontmatter from task file."""
    try:
        content = filepath.read_text(encoding="utf-8")
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                yaml_content = parts[1].strip()
                metadata = {}
                for line in yaml_content.split("\n"):
                    if ":" in line:
                        key, value = line.split(":", 1)
                        metadata[key.strip()] = value.strip()
                return metadata
    except Exception as e:
        logger.error(f"Error reading {filepath}: {e}")
    return {}


def get_completed_tasks(days: int = 7) -> list:
    """Get tasks completed in the last N days."""
    tasks = []
    cutoff = datetime.now() - timedelta(days=days)

    for filepath in DONE_FOLDER.rglob("*.md"):
        try:
            mtime = datetime.fromtimestamp(filepath.stat().st_mtime)
            if mtime >= cutoff:
                metadata = read_task_metadata(filepath)
                tasks.append({
                    "file": filepath.name,
                    "type": metadata.get("type", "task"),
                    "status": metadata.get("status", "completed"),
                    "completed": mtime.isoformat()
                })
        except Exception as e:
            logger.debug(f"Error processing {filepath}: {e}")

    return tasks


def get_pending_tasks() -> list:
    """Get tasks currently pending."""
    tasks = []

    for filepath in NEEDS_ACTION.glob("*.md"):
        metadata = read_task_metadata(filepath)
        tasks.append({
            "file": filepath.name,
            "type": metadata.get("type", "task"),
            "priority": metadata.get("priority", "normal"),
            "created": metadata.get("created", "unknown")
        })

    return tasks


def generate_briefing() -> Path:
    """Generate CEO Briefing document."""
    BRIEFINGS_FOLDER.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now()
    filename = f"{timestamp.strftime('%Y-%m-%d')}_Monday_Briefing.md"
    filepath = BRIEFINGS_FOLDER / filename

    # Gather data
    completed = get_completed_tasks(days=7)
    pending = get_pending_tasks()

    # Count by type
    email_count = sum(1 for t in completed if t.get("type") == "email")
    whatsapp_count = sum(1 for t in completed if t.get("type") == "whatsapp")
    task_count = sum(1 for t in completed if t.get("type") == "task")

    # High priority pending
    high_priority = [t for t in pending if t.get("priority") == "high"]

    # Generate content
    content = f"""---
generated: {timestamp.isoformat()}
period: {(timestamp - timedelta(days=7)).strftime('%Y-%m-%d')} to {timestamp.strftime('%Y-%m-%d')}
type: briefing
---

# Monday Morning CEO Briefing

## Executive Summary

Week of {(timestamp - timedelta(days=7)).strftime('%b %d')} - {timestamp.strftime('%b %d, %Y')}

## Activity Overview

| Metric | Count |
|--------|-------|
| Tasks Completed | {len(completed)} |
| Emails Processed | {email_count} |
| WhatsApp Messages | {whatsapp_count} |
| Pending Tasks | {len(pending)} |
| High Priority | {len(high_priority)} |

## Completed Tasks This Week

"""

    if completed:
        for task in completed[:10]:  # Show last 10
            content += f"- [x] {task['file']} ({task['type']})\n"
        if len(completed) > 10:
            content += f"\n*...and {len(completed) - 10} more*\n"
    else:
        content += "*No tasks completed this week*\n"

    content += f"\n## Pending Actions\n\n"

    if high_priority:
        content += "### High Priority\n\n"
        for task in high_priority[:5]:
            content += f"- ⚠️ {task['file']}\n"

    if len(pending) > len(high_priority):
        content += f"\n### Normal Priority ({len(pending) - len(high_priority)} items)\n\n"
        for task in pending[:5]:
            if task not in high_priority:
                content += f"- {task['file']}\n"

    if not pending:
        content += "*No pending actions*\n"

    content += f"""

## Proactive Suggestions

"""

    # Add suggestions based on data
    suggestions = []

    if len(pending) > 10:
        suggestions.append("- ⚠️ **Backlog Alert:** {} pending items. Consider batching or delegating.".format(len(pending)))

    if len(high_priority) > 3:
        suggestions.append("- 🚨 **High Priority Load:** {} urgent items need attention.".format(len(high_priority)))

    if len(completed) < 5:
        suggestions.append("- 📉 **Low Activity:** Only {} tasks completed. Check watchers are running.".format(len(completed)))

    if suggestions:
        content += "\n".join(suggestions)
    else:
        content += "- ✓ All systems operating normally\n- ✓ No bottlenecks detected"

    content += f"""

---
*Generated by AI Employee v0.2 - Silver Tier*
"""

    filepath.write_text(content, encoding="utf-8")
    logger.info(f"Generated briefing: {filepath}")
    return filepath


def main():
    """Entry point."""
    logger.info("=" * 50)
    logger.info("Daily Briefing Generator - Silver Tier")
    logger.info("=" * 50)

    filepath = generate_briefing()
    print(f"\n✓ Briefing generated: {filepath}")
    print(f"  Location: {BRIEFINGS_FOLDER}")


if __name__ == "__main__":
    main()
