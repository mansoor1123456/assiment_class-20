#!/usr/bin/env python3
"""
Email MCP Server - Silver Tier
MCP server for Gmail operations.
"""

import os
import sys
import json
import logging
import base64
from pathlib import Path
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# Configuration
VAULT_PATH = Path(__file__).parent.parent
CREDENTIALS_FILE = VAULT_PATH / "scripts" / "credentials" / "credentials.json"
TOKEN_FILE = VAULT_PATH / "scripts" / "credentials" / "token.json"
PENDING_APPROVAL = VAULT_PATH / "Pending_Approval"
LOG_FILE = VAULT_PATH / "Logs" / "email_mcp.log"

SCOPES = ["https://www.googleapis.com/auth/gmail.send", "https://www.googleapis.com/auth/gmail.compose"]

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


class EmailMCPServer:
    """MCP Server for email operations."""

    def __init__(self):
        self.service = None
        self._authenticate()

    def _authenticate(self) -> bool:
        """Authenticate with Gmail API."""
        creds = None

        if TOKEN_FILE.exists():
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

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
                    return False

                logger.info("Starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
                creds = flow.run_local_server(port=8081)

                TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
                with open(TOKEN_FILE, "w") as f:
                    f.write(creds.to_json())

        self.service = build("gmail", "v1", credentials=creds)
        return True

    def send_email(self, to: str, subject: str, body: str, attachment: str = None) -> dict:
        """Send an email."""
        try:
            # Create message
            message = MIMEText(body)
            message["to"] = to
            message["from"] = "me"
            message["subject"] = subject

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

            # Send
            sent_message = self.service.users().messages().send(
                userId="me",
                body={"raw": raw_message}
            ).execute()

            logger.info(f"Email sent to {to}: {subject}")
            return {
                "success": True,
                "message_id": sent_message["id"],
                "thread_id": sent_message["threadId"]
            }

        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return {"success": False, "error": str(e)}

    def draft_email(self, to: str, subject: str, body: str) -> dict:
        """Create a draft email."""
        try:
            message = MIMEText(body)
            message["to"] = to
            message["from"] = "me"
            message["subject"] = subject

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

            draft = self.service.users().drafts().create(
                userId="me",
                body={"message": {"raw": raw_message}}
            ).execute()

            logger.info(f"Draft created for {to}: {subject}")
            return {
                "success": True,
                "draft_id": draft["id"]
            }

        except Exception as e:
            logger.error(f"Error creating draft: {e}")
            return {"success": False, "error": str(e)}

    def create_approval_request(self, to: str, subject: str, body: str) -> Path:
        """Create approval request file for sensitive email."""
        from datetime import datetime

        PENDING_APPROVAL.mkdir(parents=True, exist_ok=True)

        safe_subject = "".join(c if c.isalnum() else "_" for c in subject[:30])
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"EMAIL_APPROVAL_{safe_subject}_{timestamp}.md"
        filepath = PENDING_APPROVAL / filename

        content = f"""---
type: approval_request
action: send_email
to: {to}
subject: {subject}
created: {datetime.now().isoformat()}
status: pending
---

## Email Details

**To:** {to}  
**Subject:** {subject}

## Body

{body}

---
**To Approve:** Move this file to /Approved folder  
**To Reject:** Move this file to /Rejected folder

*Created by Email MCP Server*
"""

        filepath.write_text(content, encoding="utf-8")
        logger.info(f"Created approval request: {filepath.name}")
        return filepath


def main():
    """MCP Server entry point - reads commands from stdin."""
    server = EmailMCPServer()

    logger.info("Email MCP Server started")

    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            tool = request.get("tool")
            params = request.get("params", {})

            if tool == "send_email":
                result = server.send_email(
                    to=params.get("to"),
                    subject=params.get("subject"),
                    body=params.get("body"),
                    attachment=params.get("attachment")
                )
            elif tool == "draft_email":
                result = server.draft_email(
                    to=params.get("to"),
                    subject=params.get("subject"),
                    body=params.get("body")
                )
            elif tool == "create_approval_request":
                result = {"success": True, "file": str(server.create_approval_request(
                    to=params.get("to"),
                    subject=params.get("subject"),
                    body=params.get("body")
                ))}
            else:
                result = {"success": False, "error": f"Unknown tool: {tool}"}

            print(json.dumps(result), flush=True)

        except Exception as e:
            print(json.dumps({"success": False, "error": str(e)}), flush=True)


if __name__ == "__main__":
    main()
