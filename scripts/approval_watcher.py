#!/usr/bin/env python3
"""
HITL Approval Watcher - Silver Tier
Monitors Pending_Approval, Approved, and Rejected folders.
"""

import os
import time
import json
import logging
import shutil
from pathlib import Path
from datetime import datetime

# Configuration
VAULT_PATH = Path(__file__).parent.parent
PENDING_APPROVAL = VAULT_PATH / "Pending_Approval"
APPROVED = VAULT_PATH / "Approved"
REJECTED = VAULT_PATH / "Rejected"
LOG_FILE = VAULT_PATH / "Logs" / "approvals.log"
CHECK_INTERVAL = 10  # seconds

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


class ApprovalWatcher:
    """Monitor approval folders and execute approved actions."""

    def __init__(self):
        self.processed_files = set()
        self._ensure_folders()

    def _ensure_folders(self):
        """Create approval folders if they don't exist."""
        PENDING_APPROVAL.mkdir(parents=True, exist_ok=True)
        APPROVED.mkdir(parents=True, exist_ok=True)
        REJECTED.mkdir(parents=True, exist_ok=True)

    def _read_metadata(self, filepath: Path) -> dict:
        """Read YAML frontmatter from file."""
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
            logger.error(f"Error reading metadata: {e}")
        return {}

    def _log_decision(self, action: str, filepath: Path, metadata: dict):
        """Log approval decision."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "file": filepath.name,
            "type": metadata.get("type", "unknown"),
            "details": {
                "to": metadata.get("to"),
                "subject": metadata.get("subject"),
                "amount": metadata.get("amount")
            }
        }

        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry) + "\n")

    def _execute_action(self, filepath: Path, metadata: dict):
        """Execute approved action."""
        action_type = metadata.get("action", "")

        logger.info(f"Executing approved action: {action_type}")

        try:
            if action_type == "send_email":
                # Call email MCP
                from email_mcp_client import call_mcp
                content = filepath.read_text(encoding="utf-8")
                # Extract body from markdown (after frontmatter)
                parts = content.split("---", 2)
                body = parts[2] if len(parts) > 2 else ""

                result = call_mcp("send_email", {
                    "to": metadata.get("to"),
                    "subject": metadata.get("subject"),
                    "body": body
                })

                if result.get("success"):
                    logger.info(f"Email sent: {metadata.get('to')}")
                else:
                    logger.error(f"Email failed: {result.get('error')}")

            elif action_type == "payment":
                # Log payment for manual processing
                logger.info(f"Payment approved: {metadata.get('amount')} to {metadata.get('recipient')}")
                # In production, call payment MCP here

            else:
                logger.warning(f"Unknown action type: {action_type}")

        except Exception as e:
            logger.error(f"Error executing action: {e}")

    def check_approved(self):
        """Check for newly approved files."""
        try:
            for filepath in APPROVED.glob("*.md"):
                if filepath.name not in self.processed_files:
                    metadata = self._read_metadata(filepath)
                    self._log_decision("approved", filepath, metadata)
                    self._execute_action(filepath, metadata)
                    self.processed_files.add(filepath.name)

                    # Move to Done after execution
                    done_folder = VAULT_PATH / "Done" / "Approvals"
                    done_folder.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(filepath), str(done_folder / filepath.name))
                    logger.info(f"Moved to Done: {filepath.name}")

        except Exception as e:
            logger.error(f"Error checking approved: {e}")

    def check_rejected(self):
        """Check for newly rejected files."""
        try:
            for filepath in REJECTED.glob("*.md"):
                if filepath.name not in self.processed_files:
                    metadata = self._read_metadata(filepath)
                    self._log_decision("rejected", filepath, metadata)
                    self.processed_files.add(filepath.name)

                    # Move to Done after logging
                    done_folder = VAULT_PATH / "Done" / "Approvals"
                    done_folder.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(filepath), str(done_folder / filepath.name))
                    logger.info(f"Rejected and archived: {filepath.name}")

        except Exception as e:
            logger.error(f"Error checking rejected: {e}")

    def list_pending(self):
        """List pending approval requests."""
        pending = list(PENDING_APPROVAL.glob("*.md"))
        if pending:
            logger.info(f"Pending approvals: {len(pending)}")
            for p in pending:
                metadata = self._read_metadata(p)
                logger.info(f"  - {p.name}: {metadata.get('action', 'unknown')}")
        return pending

    def run(self):
        """Main watcher loop."""
        logger.info("=" * 50)
        logger.info("HITL Approval Watcher - Silver Tier")
        logger.info("=" * 50)

        self._ensure_folders()
        logger.info(f"Monitoring folders:")
        logger.info(f"  Pending: {PENDING_APPROVAL}")
        logger.info(f"  Approved: {APPROVED}")
        logger.info(f"  Rejected: {REJECTED}")

        try:
            while True:
                self.check_approved()
                self.check_rejected()
                self.list_pending()
                time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            logger.info("Stopping Approval Watcher...")


def main():
    watcher = ApprovalWatcher()
    watcher.run()


if __name__ == "__main__":
    main()
