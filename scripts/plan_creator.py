#!/usr/bin/env python3
"""
Plan Creator - Silver Tier
Creates Plan.md files from tasks using Claude Code reasoning.
"""

import os
import sys
import subprocess
import logging
import argparse
from pathlib import Path
from datetime import datetime

# Configuration
VAULT_PATH = Path(__file__).parent.parent
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
PLANS_FOLDER = VAULT_PATH / "Plans"
LOG_FILE = VAULT_PATH / "Logs" / "plan_creator.log"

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
                metadata["_body"] = parts[2].strip()
                return metadata
    except Exception as e:
        logger.error(f"Error reading {filepath}: {e}")
    return {}


def create_plan(task_file: Path, task_data: dict) -> Path:
    """Create a plan file for the given task."""
    PLANS_FOLDER.mkdir(parents=True, exist_ok=True)

    # Generate plan filename
    safe_name = "".join(c if c.isalnum() else "_" for c in task_file.stem[:40])
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    plan_filename = f"PLAN_{safe_name}_{timestamp}.md"
    plan_path = PLANS_FOLDER / plan_filename

    # Extract task info
    task_type = task_data.get("type", "task")
    task_from = task_data.get("from", "Unknown")
    task_subject = task_data.get("subject", task_file.stem)
    priority = task_data.get("priority", "normal")

    # Determine steps based on task type
    steps = []
    approvals = []

    if task_type == "email":
        steps = [
            f"[x] Read email from {task_from}",
            f"[x] Identify subject: {task_subject}",
            "[ ] Analyze email content and intent",
            "[ ] Determine required response action",
            "[ ] Draft response (requires approval if new contact)",
            "[ ] Send response after approval",
            "[ ] Archive email"
        ]
        approvals.append("send_email")

    elif task_type == "whatsapp":
        steps = [
            f"[x] Read WhatsApp message from {task_from}",
            "[ ] Analyze message content",
            "[ ] Determine urgency and priority",
            "[ ] Draft response",
            "[ ] Send response",
            "[ ] Mark as processed"
        ]

    elif task_type == "file_drop":
        steps = [
            "[ ] Read file content",
            "[ ] Identify file type and purpose",
            "[ ] Determine required action",
            "[ ] Process file",
            "[ ] Archive or respond"
        ]

    else:
        steps = [
            "[ ] Read and understand task",
            "[ ] Break down into subtasks",
            "[ ] Execute subtasks",
            "[ ] Verify completion",
            "[ ] Move to Done"
        ]

    # Generate plan content
    content = f"""---
created: {datetime.now().isoformat()}
status: pending
objective: Process {task_type} from {task_from}
related_task: {task_file.name}
priority: {priority}
approvals_needed: {approvals if approvals else "none"}
---

# Plan: {task_subject}

## Objective

Process and respond to {task_type} from {task_from}

## Task Details

- **Type:** {task_type}
- **From:** {task_from}
- **Subject:** {task_subject}
- **Priority:** {priority}
- **Source:** {task_file.name}

## Steps

"""

    for step in steps:
        content += f"- {step}\n"

    content += f"""

## Dependencies

"""

    if approvals:
        content += f"- Requires approval for: {', '.join(approvals)}\n"
    else:
        content += "- No special dependencies\n"

    content += f"""

## Notes

Auto-generated plan by Plan Creator.
Review and execute steps in order.

---
*Created by Plan Creator - Silver Tier*
"""

    plan_path.write_text(content, encoding="utf-8")
    logger.info(f"Created plan: {plan_path}")
    return plan_path


def process_all_tasks() -> list:
    """Process all tasks in Needs_Action folder."""
    created_plans = []

    for task_file in NEEDS_ACTION.glob("*.md"):
        # Check if plan already exists
        existing_plans = list(PLANS_FOLDER.glob(f"PLAN_{task_file.stem}*.md"))
        if existing_plans:
            logger.info(f"Plan already exists for {task_file.name}")
            continue

        task_data = read_task_metadata(task_file)
        if task_data:
            plan_path = create_plan(task_file, task_data)
            created_plans.append(str(plan_path))
            logger.info(f"Created plan for: {task_file.name}")

    return created_plans


def process_single_task(task_name: str) -> str:
    """Process a single task by name."""
    # Try to find the task file
    task_file = NEEDS_ACTION / task_name
    if not task_file.exists():
        # Try without extension
        task_file = NEEDS_ACTION / f"{task_name}.md"

    if not task_file.exists():
        # Search for partial match
        matches = list(NEEDS_ACTION.glob(f"*{task_name}*"))
        if matches:
            task_file = matches[0]
        else:
            logger.error(f"Task not found: {task_name}")
            return None

    task_data = read_task_metadata(task_file)
    if task_data:
        plan_path = create_plan(task_file, task_data)
        return str(plan_path)
    return None


def main():
    parser = argparse.ArgumentParser(description="Plan Creator - Silver Tier")
    parser.add_argument("--task", "-t", help="Process specific task")
    parser.add_argument("--batch", "-b", action="store_true", help="Process all tasks")
    parser.add_argument("--auto", "-a", action="store_true", help="Auto mode (newest task only)")

    args = parser.parse_args()

    logger.info("=" * 50)
    logger.info("Plan Creator - Silver Tier")
    logger.info("=" * 50)

    if args.batch:
        plans = process_all_tasks()
        print(f"\n✓ Created {len(plans)} plans:")
        for plan in plans:
            print(f"  - {plan}")

    elif args.task:
        plan = process_single_task(args.task)
        if plan:
            print(f"\n✓ Plan created: {plan}")
        else:
            print("\n✗ Failed to create plan")
            sys.exit(1)

    elif args.auto:
        # Process newest task only
        tasks = sorted(NEEDS_ACTION.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        if tasks:
            plan = process_single_task(tasks[0].name)
            if plan:
                print(f"\n✓ Plan created: {plan}")
        else:
            print("No tasks to process")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
