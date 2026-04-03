#!/usr/bin/env python3
"""
Gmail Watcher - Silver Tier
Monitors Gmail inbox and creates action files in Needs_Action folder.
"""

import os
import time
import logging
import base64
from pathlib import Path
from datetime import datetime
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Configuration
VAULT_PATH = Path(__file__).parent.parent
CREDENTIALS_FILE = VAULT_PATH / "scripts" / "credentials" / "credentials.json"
TOKEN_FILE = VAULT_PATH / "scripts" / "credentials" / "token.json"
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
LOG_FILE = VAULT_PATH / "Logs" / "gmail_watcher.log"

# Gmail API scopes
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# Keywords to prioritize
KEYWORDS = ["urgent", "asap", "invoice", "payment", "help", "pricing", "quote"]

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


class GmailWatcher:
    """Monitor Gmail inbox for new messages."""

    def __init__(self, check_interval: int = 120):
        self.check_interval = check_interval
        self.processed_ids = set()
        self.service = None
        self._load_processed_ids()

    def _load_processed_ids(self):
        """Load previously processed message IDs to avoid duplicates."""
        cache_file = VAULT_PATH / "scripts" / "cache" / "gmail_processed.json"
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        if cache_file.exists():
            import json
            try:
                with open(cache_file, "r") as f:
                    data = json.load(f)
                    self.processed_ids = set(data.get("processed_ids", []))
            except Exception as e:
                logger.error(f"Error loading cache: {e}")

    def _save_processed_ids(self):
        """Save processed message IDs to cache."""
        import json
        cache_file = VAULT_PATH / "scripts" / "cache" / "gmail_processed.json"
        # Keep only last 1000 IDs to prevent unbounded growth
        ids_list = list(self.processed_ids)[-1000:]
        with open(cache_file, "w") as f:
            json.dump({"processed_ids": ids_list}, f)

    def authenticate(self) -> bool:
        """Authenticate with Gmail API."""
        creds = None

        # Load existing token
        if TOKEN_FILE.exists():
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    logger.error(f"Token refresh failed: {e}")
                    creds = None

            if not creds:
                if not CREDENTIALS_FILE.exists():
                    logger.error(f"Credentials file not found: {CREDENTIALS_FILE}")
                    logger.error("Please download credentials.json from Google Cloud Console")
                    return False

                logger.info("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
                creds = flow.run_local_server(port=8080)

                # Save token
                TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
                with open(TOKEN_FILE, "w") as f:
                    f.write(creds.to_json())
                logger.info("Credentials saved")

        self.service = build("gmail", "v1", credentials=creds)
        return True

    def check_for_updates(self) -> list:
        """Check for new unread important emails."""
        if not self.service:
            return []

        try:
            # Search for unread important messages
            results = self.service.users().messages().list(
                userId="me",
                q="is:unread",
                maxResults=10
            ).execute()

            messages = results.get("messages", [])
            new_messages = []

            for msg in messages:
                if msg["id"] not in self.processed_ids:
                    new_messages.append(msg)
                    self.processed_ids.add(msg["id"])

            # Save cache
            if new_messages:
                self._save_processed_ids()

            return new_messages

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            return []

    def get_message_details(self, message_id: str) -> dict:
        """Get full message details."""
        try:
            message = self.service.users().messages().get(
                userId="me",
                id=message_id,
                format="full"
            ).execute()

            # Extract headers
            headers = message.get("payload", {}).get("headers", [])
            header_dict = {}
            for h in headers:
                header_dict[h["name"]] = h["value"]

            # Get body
            body = ""
            payload = message.get("payload", {})
            if "body" in payload and payload["body"].get("data"):
                body = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8")
            elif "parts" in payload:
                for part in payload["parts"]:
                    if part["mimeType"] == "text/plain" and part["body"].get("data"):
                        body = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8")
                        break

            return {
                "id": message_id,
                "from": header_dict.get("From", "Unknown"),
                "to": header_dict.get("To", ""),
                "subject": header_dict.get("Subject", "No Subject"),
                "date": header_dict.get("Date", ""),
                "snippet": message.get("snippet", ""),
                "body": body
            }

        except Exception as e:
            logger.error(f"Error getting message details: {e}")
            return None

    def create_action_file(self, message: dict) -> Path:
        """Create action file in Needs_Action folder."""
        # Determine priority based on keywords
        subject_lower = message["subject"].lower()
        snippet_lower = message["snippet"].lower()
        priority = "high" if any(kw in subject_lower or kw in snippet_lower for kw in KEYWORDS) else "normal"

        # Create filename
        safe_subject = "".join(c if c.isalnum() else "_" for c in message["subject"][:30])
        filename = f"EMAIL_{safe_subject}_{message['id']}.md"
        filepath = NEEDS_ACTION / filename

        # Create content
        content = f"""---
type: email
from: {message['from']}
to: {message['to']}
subject: {message['subject']}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
---

## Email Content

**From:** {message['from']}  
**Date:** {message['date']}  
**Subject:** {message['subject']}

{message['body'] if message['body'] else message['snippet']}

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing

---
*Created by Gmail Watcher*
"""

        filepath.write_text(content, encoding="utf-8")
        logger.info(f"Created action file: {filepath.name}")
        return filepath

    def run(self):
        """Main watcher loop."""
        logger.info("=" * 50)
        logger.info("Gmail Watcher - Silver Tier")
        logger.info("=" * 50)

        # Authenticate
        if not self.authenticate():
            logger.error("Authentication failed. Exiting.")
            return

        logger.info(f"Monitoring Gmail every {self.check_interval} seconds")
        logger.info(f"Watching folder: {NEEDS_ACTION}")

        try:
            while True:
                try:
                    messages = self.check_for_updates()
                    for msg in messages:
                        details = self.get_message_details(msg["id"])
                        if details:
                            self.create_action_file(details)

                except Exception as e:
                    logger.error(f"Error in watch loop: {e}")

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            logger.info("Stopping Gmail Watcher...")


def main():
    """Entry point."""
    NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
    watcher = GmailWatcher(check_interval=120)
    watcher.run()


if __name__ == "__main__":
    main()
