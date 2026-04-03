#!/usr/bin/env python3
"""
LinkedIn Watcher - Silver Tier
Monitors LinkedIn for new notifications, messages, and mentions.
Uses Playwright for browser automation.
"""

import os
import time
import logging
import hashlib
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Configuration
VAULT_PATH = Path(__file__).parent.parent
SESSION_PATH = VAULT_PATH / "scripts" / "linkedin_session"
NEEDS_ACTION = VAULT_PATH / "Needs_Action"
LOG_FILE = VAULT_PATH / "Logs" / "linkedin_watcher.log"

# Keywords to prioritize (business opportunities)
KEYWORDS = [
    "interested", "opportunity", "partnership", "collaboration",
    "hiring", "project", "proposal", "quote", "pricing",
    "service", "buy", "purchase", "recommend", "looking for"
]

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


class LinkedInWatcher:
    """Monitor LinkedIn for new messages and mentions."""

    def __init__(self, check_interval: int = 300):
        self.check_interval = check_interval
        self.session_path = SESSION_PATH
        self.processed_items = set()
        self._load_processed_items()

    def _load_processed_items(self):
        """Load previously processed item hashes."""
        import json
        cache_file = VAULT_PATH / "scripts" / "cache" / "linkedin_processed.json"
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        if cache_file.exists():
            try:
                with open(cache_file, "r") as f:
                    data = json.load(f)
                    self.processed_items = set(data.get("processed", []))
            except Exception as e:
                logger.error(f"Error loading cache: {e}")

    def _save_processed_items(self):
        """Save processed item hashes."""
        import json
        cache_file = VAULT_PATH / "scripts" / "cache" / "linkedin_processed.json"
        # Keep only last 500 to prevent unbounded growth
        items_list = list(self.processed_items)[-500:]
        with open(cache_file, "w") as f:
            json.dump({"processed": items_list}, f)

    def _item_hash(self, item_type: str, content: str) -> str:
        """Create unique hash for item."""
        content_str = f"{item_type}:{content}"
        return hashlib.md5(content_str.encode()).hexdigest()

    def check_for_updates(self) -> list:
        """Check LinkedIn for new notifications and messages."""
        items = []

        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=True,
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--no-sandbox"
                    ]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                try:
                    # Navigate to LinkedIn
                    page.goto("https://www.linkedin.com", timeout=60000)

                    # Wait for page to load
                    time.sleep(5)

                    # Check if logged in by looking for feed
                    try:
                        page.wait_for_selector('[data-testid="update-components-create-post"]', timeout=10000)
                    except PlaywrightTimeout:
                        logger.warning("LinkedIn not logged in - may need authentication")
                        browser.close()
                        return []

                    # Check notifications
                    try:
                        # Click on notifications bell
                        notification_btn = page.query_selector('[aria-label="Notifications"]')
                        if notification_btn:
                            notification_btn.click(timeout=5000)
                            time.sleep(2)

                            # Get recent notifications
                            notifications = page.query_selector_all(
                                '[data-testid="notification-item"]'
                            )

                            for notif in notifications[:5]:  # Limit to 5
                                try:
                                    notif_text = notif.inner_text(timeout=2000)
                                    
                                    # Check for keywords
                                    text_lower = notif_text.lower()
                                    if any(kw in text_lower for kw in KEYWORDS):
                                        item_hash = self._item_hash("notification", notif_text)
                                        if item_hash not in self.processed_items:
                                            items.append({
                                                "type": "notification",
                                                "content": notif_text,
                                                "hash": item_hash
                                            })
                                            self.processed_items.add(item_hash)
                                except Exception as e:
                                    logger.debug(f"Error processing notification: {e}")
                                    continue

                    except Exception as e:
                        logger.debug(f"Error checking notifications: {e}")

                    # Check messaging
                    try:
                        # Navigate to messaging
                        page.goto("https://www.linkedin.com/messaging/", timeout=30000)
                        time.sleep(3)

                        # Find conversations with unread messages
                        conversations = page.query_selector_all(
                            '[aria-label*="unread"], [data-message-unread="true"]'
                        )

                        for conv in conversations[:5]:
                            try:
                                conv_text = conv.inner_text(timeout=2000)
                                
                                # Check for keywords
                                text_lower = conv_text.lower()
                                if any(kw in text_lower for kw in KEYWORDS):
                                    item_hash = self._item_hash("message", conv_text)
                                    if item_hash not in self.processed_items:
                                        items.append({
                                            "type": "message",
                                            "content": conv_text,
                                            "hash": item_hash
                                        })
                                        self.processed_items.add(item_hash)
                            except Exception as e:
                                logger.debug(f"Error processing message: {e}")
                                continue

                    except Exception as e:
                        logger.debug(f"Error checking messages: {e}")

                finally:
                    browser.close()

                # Save cache if we found items
                if items:
                    self._save_processed_items()

        except Exception as e:
            logger.error(f"LinkedIn watcher error: {e}")

        return items

    def create_action_file(self, item: dict) -> Path:
        """Create action file in Needs_Action folder."""
        # Determine priority
        content_lower = item["content"].lower()
        priority = "high" if any(kw in content_lower for kw in KEYWORDS) else "normal"

        # Create filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        item_type = item["type"].upper()
        filename = f"LINKEDIN_{item_type}_{timestamp}.md"
        filepath = NEEDS_ACTION / filename

        # Truncate content for filename
        safe_content = "".join(
            c if c.isalnum() else "_" for c in item["content"][:30]
        )

        # Create content
        content = f"""---
type: linkedin_{item['type']}
source: LinkedIn
received: {datetime.now().isoformat()}
priority: {priority}
status: pending
---

## {item_type.title()} Content

{item['content']}

## Suggested Actions

- [ ] Review and respond
- [ ] Save to CRM
- [ ] Follow up if needed

---
*Created by LinkedIn Watcher*
"""

        filepath.write_text(content, encoding="utf-8")
        logger.info(f"Created action file: {filepath.name}")
        return filepath

    def run(self):
        """Main watcher loop."""
        logger.info("=" * 50)
        logger.info("LinkedIn Watcher - Silver Tier")
        logger.info("=" * 50)

        # Ensure session directory exists
        self.session_path.mkdir(parents=True, exist_ok=True)

        logger.info(f"Session path: {self.session_path}")
        logger.info(f"Monitoring LinkedIn every {self.check_interval} seconds")
        logger.info("Note: First run may require manual LinkedIn login")

        try:
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        self.create_action_file(item)

                except Exception as e:
                    logger.error(f"Error in watch loop: {e}")

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            logger.info("Stopping LinkedIn Watcher...")


def main():
    """Entry point."""
    NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
    watcher = LinkedInWatcher(check_interval=300)  # Check every 5 minutes
    watcher.run()


if __name__ == "__main__":
    main()
