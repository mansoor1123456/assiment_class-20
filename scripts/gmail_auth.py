#!/usr/bin/env python3
"""
Gmail OAuth Authentication - One-time setup
"""

import sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

VAULT_PATH = Path(__file__).parent.parent
CREDENTIALS_FILE = VAULT_PATH / "scripts" / "credentials" / "credentials.json"
TOKEN_FILE = VAULT_PATH / "scripts" / "credentials" / "token.json"
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def main():
    if not CREDENTIALS_FILE.exists():
        print(f"ERROR: Credentials file not found: {CREDENTIALS_FILE}")
        print("\nSteps to get credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download credentials.json")
        print(f"6. Save to: {CREDENTIALS_FILE}")
        sys.exit(1)

    print("Starting Gmail OAuth flow...")
    print("Browser will open for authentication")

    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    creds = flow.run_local_server(port=8080)

    # Save token
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TOKEN_FILE, "w") as f:
        f.write(creds.to_json())

    print(f"\n✓ Authentication successful!")
    print(f"Token saved to: {TOKEN_FILE}")
    print("\nYou can now run: python scripts/gmail_watcher.py")


if __name__ == "__main__":
    main()
