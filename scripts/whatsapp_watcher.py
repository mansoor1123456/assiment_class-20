#!/usr/bin/env python3
"""
WhatsApp Watcher - Silver Tier
Monitors WhatsApp Web for new messages and creates action files.
Uses Playwright for browser automation.
"""

import time
import logging
import hashlib
import json
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Configuration
VAULT_PATH = Path(__file__).parent.parent
SESSION_PATH = VAULT_PATH / "scripts" / "whatsapp_session"
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
LOG_FILE = VAULT_PATH / "Logs" / "whatsapp_watcher.log"
CACHE_FILE = VAULT_PATH / "scripts" / "cache" / "whatsapp_processed.json"

# Keywords to prioritize
KEYWORDS = ["urgent", "asap", "invoice", "payment", "help", "pricing", "quote", "buy", "purchase"]

# Setup logging - use basicConfig without handlers initially
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

# Console handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# File handler (created after ensuring directory exists)
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


class WhatsAppWatcher:
    """Monitor WhatsApp Web for new messages."""

    def __init__(self, check_interval: int = 30):
        self.check_interval = check_interval
        self.session_path = SESSION_PATH
        self.processed_messages = set()
        self._load_processed_messages()

    def _load_processed_messages(self):
        """Load previously processed message hashes."""
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        if CACHE_FILE.exists():
            try:
                with open(CACHE_FILE, "r") as f:
                    data = json.load(f)
                    self.processed_messages = set(data.get("processed", []))
            except Exception as e:
                logger.error(f"Error loading cache: {e}")

    def _save_processed_messages(self):
        """Save processed message hashes."""
        # Keep only last 500 to prevent unbounded growth
        msgs_list = list(self.processed_messages)[-500:]
        with open(CACHE_FILE, "w") as f:
            json.dump({"processed": msgs_list}, f)

    def _message_hash(self, chat: str, text: str) -> str:
        """Create unique hash for message."""
        content = f"{chat}:{text}"
        return hashlib.md5(content.encode()).hexdigest()

    def check_for_updates(self) -> list:
        """Check WhatsApp Web for new messages with keywords."""
        messages = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context (saves session)
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,  # Run in background
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--no-sandbox",
                        "--disable-dev-shm-usage"
                    ]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                try:
                    # Navigate to WhatsApp Web
                    page.goto("https://web.whatsapp.com", timeout=60000)
                    
                    # Wait for chat list to load
                    try:
                        page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                    except PlaywrightTimeout:
                        logger.warning("WhatsApp Web not loaded - may need QR scan")
                        logger.warning("Please run: python whatsapp_login.py to re-authenticate")
                        browser.close()
                        return []

                    # Give it a moment to load messages
                    time.sleep(2)

                    # Check if logged in (look for QR code)
                    try:
                        qr_detected = page.query_selector('[data-testid="qr-code"]')
                        if qr_detected:
                            logger.warning("QR code detected - session expired")
                            logger.warning("Please run: python whatsapp_login.py to re-authenticate")
                            browser.close()
                            return []
                    except:
                        pass  # QR selector not found, likely logged in

                    # Find chats with unread messages
                    try:
                        unread_chats = page.query_selector_all(
                            '[aria-label*="unread"], [data-testid="unread-mark"]'
                        )

                        for chat in unread_chats[:5]:  # Limit to 5 chats
                            try:
                                chat_name = chat.inner_text(timeout=2000)
                                text_lower = chat_name.lower()
                                
                                if any(kw in text_lower for kw in KEYWORDS):
                                    msg_hash = self._message_hash(chat_name, text_lower)
                                    if msg_hash not in self.processed_messages:
                                        messages.append({
                                            "chat": chat_name,
                                            "text": chat_name,
                                            "hash": msg_hash
                                        })
                                        self.processed_messages.add(msg_hash)
                            except Exception as e:
                                logger.debug(f"Error processing chat: {e}")
                                continue

                    except Exception as e:
                        logger.debug(f"Error finding unread chats: {e}")

                finally:
                    browser.close()

                # Save cache if we found messages
                if messages:
                    self._save_processed_messages()

        except Exception as e:
            logger.error(f"WhatsApp watcher error: {e}")

        return messages

    def create_action_file(self, message: dict):
        """Create action file in Needs_Action folder."""
        text_lower = message["text"].lower()
        priority = "high" if any(kw in text_lower for kw in KEYWORDS) else "normal"

        safe_chat = "".join(c if c.isalnum() else "_" for c in message["chat"][:20])
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"WHATSAPP_{safe_chat}_{timestamp}.md"
        filepath = NEEDS_ACTION / filename

        content = f"""---
type: whatsapp
from: {message['chat']}
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
---

## Message Content

{message['text']}

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Mark as processed

---
*Created by WhatsApp Watcher*
"""
        filepath.write_text(content, encoding="utf-8")
        logger.info(f"Created action file: {filepath.name}")

    def run(self):
        """Main watcher loop."""
        logger.info("=" * 50)
        logger.info("WhatsApp Watcher - Silver Tier")
        logger.info("=" * 50)
        NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
        self.session_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Session path: {self.session_path}")
        logger.info(f"Monitoring WhatsApp every {self.check_interval} seconds")
        logger.info("Note: First run requires QR code scan via whatsapp_login.py")

        try:
            while True:
                messages = self.check_for_updates()
                for msg in messages:
                    self.create_action_file(msg)
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            logger.info("Stopping WhatsApp Watcher...")


def main():
    watcher = WhatsAppWatcher(check_interval=30)
    watcher.run()


if __name__ == "__main__":
    main()
