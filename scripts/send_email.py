#!/usr/bin/env python3
"""
Direct Email Sender - Sends email with inline auth
"""

import sys
import base64
from pathlib import Path
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# Configuration
CREDENTIALS_FILE = Path("credentials/credentials.json")
TOKEN_FILE = Path("credentials/token.json")
SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.compose"
]


def authenticate():
    """Authenticate and return Gmail service."""
    creds = None
    
    # Try existing token
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # Refresh or get new credentials
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                creds = None
        
        if not creds:
            print("[INFO] Opening browser for authentication...")
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=8080, open_browser=True)
            
            # Save token
            TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(TOKEN_FILE, "w") as f:
                f.write(creds.to_json())
            print("[OK] Authentication complete!")
    
    return build("gmail", "v1", credentials=creds)


def send_email(service, to, subject, body):
    """Send email via Gmail API."""
    # Create message
    message = MIMEText(body)
    message["to"] = to
    message["from"] = "me"
    message["subject"] = subject
    
    # Encode
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    
    # Send
    sent_message = service.users().messages().send(
        userId="me",
        body={"raw": raw_message}
    ).execute()
    
    return sent_message


def main():
    if len(sys.argv) < 4:
        print("Usage: python send_email.py <to> <subject> <body>")
        sys.exit(1)
    
    to = sys.argv[1]
    subject = sys.argv[2]
    body = sys.argv[3]
    
    print("=" * 60)
    print("Sending Email")
    print("=" * 60)
    print(f"To: {to}")
    print(f"Subject: {subject}")
    print(f"Body: {body[:50]}...")
    print()
    
    try:
        # Authenticate
        service = authenticate()
        
        # Send
        print("Sending...")
        result = send_email(service, to, subject, body)
        
        print()
        print("=" * 60)
        print("[OK] Email sent successfully!")
        print(f"Message ID: {result['id']}")
        print(f"Thread ID: {result['threadId']}")
        print("=" * 60)
        
    except Exception as e:
        print()
        print("=" * 60)
        print(f"[ERROR] Failed: {e}")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
