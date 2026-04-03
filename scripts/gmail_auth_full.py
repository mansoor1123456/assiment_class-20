#!/usr/bin/env python3
"""
Gmail Authentication - Full Access
Re-authenticate with send/compose permissions.
"""

import sys
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

VAULT_PATH = Path(__file__).parent.parent
CREDENTIALS_FILE = VAULT_PATH / "credentials" / "credentials.json"
TOKEN_FILE = VAULT_PATH / "credentials" / "token.json"

# Full Gmail scopes for sending
SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.readonly"
]


def main():
    print("=" * 60)
    print("Gmail Authentication - Full Access")
    print("=" * 60)
    print()
    
    if not CREDENTIALS_FILE.exists():
        print(f"ERROR: Credentials file not found: {CREDENTIALS_FILE}")
        sys.exit(1)
    
    # Try to load and refresh existing token
    creds = None
    if TOKEN_FILE.exists():
        print("Found existing token, checking...")
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
            if creds.valid:
                print("✓ Existing token is valid!")
                return
            elif creds.expired and creds.refresh_token:
                print("Token expired, attempting refresh...")
                creds.refresh(Request())
                print("✓ Token refreshed successfully!")
                # Save updated token
                with open(TOKEN_FILE, "w") as f:
                    f.write(creds.to_json())
                return
            else:
                print("Token cannot be refreshed, re-authenticating...")
        except Exception as e:
            print(f"Token error: {e}")
            creds = None
    
    # Start OAuth flow
    print()
    print("Opening browser for authentication...")
    print("Please grant permissions when prompted.")
    print()
    
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
    creds = flow.run_local_server(port=8080)
    
    # Save token
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TOKEN_FILE, "w") as f:
        f.write(creds.to_json())
    
    print()
    print("=" * 60)
    print("✓ Authentication successful!")
    print(f"Token saved to: {TOKEN_FILE}")
    print("Scopes granted:")
    for scope in SCOPES:
        print(f"  - {scope}")
    print("=" * 60)


if __name__ == "__main__":
    main()
