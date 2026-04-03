#!/usr/bin/env python3
"""
Obsidian Vault Watcher - Bronze Tier
Auto workflow + Plans + Dashboard Live Update
"""

import time
import logging
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

# Vault path
VAULT_PATH = Path(__file__).parent.parent

# Folders
FOLDERS = {
    "inbox": VAULT_PATH / "Inbox",
    "needs_action": VAULT_PATH / "Needs_Action",
    "plans": VAULT_PATH / "Plans",
    "done": VAULT_PATH / "Done",
    "logs": VAULT_PATH / "Logs",
}

DASHBOARD_FILE = VAULT_PATH / "Dashboard.md"

# Logging
LOG_FILE = FOLDERS["logs"] / "watcher.log"
FOLDERS["logs"].mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Workflow order
WORKFLOW = ["inbox", "needs_action", "plans", "done"]

STATUS_MAP = {
    "inbox": "pending",
    "needs_action": "pending",
    "plans": "pending",
    "done": "completed"
}


class TaskHandler(FileSystemEventHandler):

    def _should_process(self, file_path: Path):
        return file_path.suffix.lower() == ".md" and not file_path.name.startswith("~")

    def _update_status(self, file_path: Path, status: str):
        try:
            content = file_path.read_text(encoding="utf-8")

            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    yaml = parts[1].strip()
                    body = parts[2]

                    lines = yaml.split("\n")
                    updated = False
                    new_lines = []

                    for line in lines:
                        if line.startswith("status:"):
                            new_lines.append(f"status: {status}")
                            updated = True
                        else:
                            new_lines.append(line)

                    if not updated:
                        new_lines.insert(0, f"status: {status}")

                    new_yaml = "\n".join(new_lines)

                    file_path.write_text(
                        f"---\n{new_yaml}\n---\n{body}",
                        encoding="utf-8"
                    )
        except Exception as e:
            logger.error(f"Status update error: {e}")

    def _update_dashboard(self):
        try:
            pending = len(list(FOLDERS["needs_action"].glob("*.md")))
            in_plans = len(list(FOLDERS["plans"].glob("*.md")))
            completed = len(list(FOLDERS["done"].glob("*.md")))

            content = f"""# Dashboard

## Live Status

Pending Tasks: {pending}  
In Plans: {in_plans}  
Completed Tasks: {completed}  
Last Updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## Quick Links
- [[Inbox]]
- [[Needs_Action]]
- [[Plans]]
- [[Done]]
"""
            DASHBOARD_FILE.write_text(content, encoding="utf-8")
            logger.info("Dashboard updated")
        except Exception as e:
            logger.error(f"Dashboard error: {e}")

    def _move_to_next(self, file_path: Path, current_folder: str):
        try:
            idx = WORKFLOW.index(current_folder)
            if idx < len(WORKFLOW) - 1:
                next_folder = WORKFLOW[idx + 1]
                dest = FOLDERS[next_folder] / file_path.name

                if file_path.exists():
                    file_path.replace(dest)
                    self._update_status(dest, STATUS_MAP[next_folder])
                    logger.info(f"Moved: {current_folder} -> {next_folder} ({file_path.name})")

                    # Dashboard live update
                    self._update_dashboard()
        except Exception as e:
            logger.error(f"Workflow error: {e}")

    def on_created(self, event):
        if isinstance(event, FileCreatedEvent):
            file_path = Path(event.src_path)

            if not self._should_process(file_path):
                return

            folder = None
            for name, path in FOLDERS.items():
                if file_path.parent == path:
                    folder = name
                    break

            if folder is None:
                return

            logger.info(f"New file in {folder}: {file_path.name}")

            if folder in WORKFLOW:
                self._move_to_next(file_path, folder)


def main():
    logger.info("Starting Watcher...")

    # Ensure all folders exist
    for f in FOLDERS.values():
        f.mkdir(exist_ok=True)

    event_handler = TaskHandler()
    observer = Observer()

    # Monitor all workflow folders
    for name in ["inbox", "needs_action", "plans", "done"]:
        observer.schedule(event_handler, str(FOLDERS[name]), recursive=False)
        logger.info(f"Monitoring: {name}")

    observer.start()
    logger.info("Watcher running...")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        logger.info("Stopped")

    observer.join()


if __name__ == "__main__":
    main()