#!/usr/bin/env python3
"""
WhatsApp Login - One-time QR code scan
"""

from pathlib import Path
from playwright.sync_api import sync_playwright

VAULT_PATH = Path(__file__).parent.parent
SESSION_PATH = VAULT_PATH / "scripts" / "whatsapp_session"


def main():
    print("=" * 50)
    print("WhatsApp Login - Silver Tier")
    print("=" * 50)

    SESSION_PATH.mkdir(parents=True, exist_ok=True)
    print(f"Session will be saved to: {SESSION_PATH}")
    print()
    print("Instructions:")
    print("1. Browser will open to WhatsApp Web")
    print("2. Scan the QR code with your phone")
    print("3. Wait for chat list to load")
    print("4. Then come back here and press Enter")
    print()

    input("Press Enter to continue...")

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            SESSION_PATH,
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )

        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://web.whatsapp.com")

        print("\nWaiting for you to scan QR code and load chats...")

        input("\nAfter scanning QR and chats load, press Enter to close...")

        browser.close()

    print("\n✓ Session saved!")
    print("\nNow run: python whatsapp_watcher.py")


if __name__ == "__main__":
    main()