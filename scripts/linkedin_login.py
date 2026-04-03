#!/usr/bin/env python3
"""
LinkedIn Login - One-time authentication
"""

import time
from pathlib import Path
from playwright.sync_api import sync_playwright

VAULT_PATH = Path(__file__).parent.parent
SESSION_PATH = VAULT_PATH / "scripts" / "linkedin_session"


def main():
    print("=" * 50)
    print("LinkedIn Login - Silver Tier")
    print("=" * 50)

    SESSION_PATH.mkdir(parents=True, exist_ok=True)
    print(f"Session will be saved to: {SESSION_PATH}")
    print()
    print("Instructions:")
    print("1. Browser will open to LinkedIn")
    print("2. Login with your credentials")
    print("3. Wait for feed to load")
    print("4. Close browser when done")
    print()
    input("Press Enter to continue...")

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            SESSION_PATH,
            headless=False,  # Visible for login
            args=["--disable-blink-features=AutomationControlled"]
        )

        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://www.linkedin.com")

        print("\nWaiting for you to login...")
        print("Close the browser window when done")

        try:
            while browser.is_connected():
                time.sleep(1)
        except KeyboardInterrupt:
            pass

    print("\n✓ Session saved!")
    print("\nYou can now run: python scripts/linkedin_post.py")


if __name__ == "__main__":
    main()
