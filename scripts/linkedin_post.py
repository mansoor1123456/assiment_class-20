#!/usr/bin/env python3
"""
LinkedIn Poster - Silver Tier
Create and publish posts on LinkedIn using Playwright.
"""

import os
import time
import logging
import argparse
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

# Configuration
VAULT_PATH = Path(__file__).parent.parent
SESSION_PATH = VAULT_PATH / "scripts" / "linkedin_session"
LOG_FILE = VAULT_PATH / "Logs" / "linkedin_posts.log"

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


class LinkedInPoster:
    """Post to LinkedIn using browser automation."""

    def __init__(self, headless: bool = True):
        self.headless = headless
        self.session_path = SESSION_PATH

    def post(self, content: str, hashtags: list = None) -> bool:
        """Create a post on LinkedIn."""
        try:
            with sync_playwright() as p:
                # Launch browser with saved session
                browser = p.chromium.launch_persistent_context(
                    self.session_path,
                    headless=self.headless,
                    args=["--disable-blink-features=AutomationControlled"]
                )

                page = browser.pages[0] if browser.pages else browser.new_page()

                try:
                    # Go to LinkedIn feed
                    page.goto("https://www.linkedin.com/feed", timeout=60000)

                    # Wait for page to load
                    time.sleep(3)

                    # Find and click the post creation box
                    try:
                        # Try different selectors for post input
                        post_selectors = [
                            '[aria-label="Start a post"]',
                            '[data-testid="update-components-create-post"]',
                            'div[role="button"]:has-text("Start a post")'
                        ]

                        post_button = None
                        for selector in post_selectors:
                            try:
                                post_button = page.query_selector(selector)
                                if post_button:
                                    break
                            except:
                                continue

                        if post_button:
                            post_button.click(timeout=5000)
                            time.sleep(2)
                        else:
                            logger.warning("Post button not found, trying alternative approach")

                    except Exception as e:
                        logger.debug(f"Error finding post button: {e}")

                    # Find the text editor and type content
                    try:
                        # Look for the editor element
                        editor_selectors = [
                            '[aria-label="What do you want to talk about?"]',
                            '[contenteditable="true"]',
                            'div[contenteditable="true"][role="textbox"]'
                        ]

                        editor = None
                        for selector in editor_selectors:
                            try:
                                editor = page.query_selector(selector)
                                if editor and editor.is_visible(timeout=3000):
                                    break
                            except:
                                continue

                        if editor:
                            # Clear any existing content
                            editor.fill("")
                            
                            # Type the content
                            editor.type(content, delay=50)
                            time.sleep(1)

                            # Add hashtags if provided
                            if hashtags:
                                for tag in hashtags:
                                    editor.type(f" {tag}", delay=50)
                                    time.sleep(0.5)

                            logger.info(f"Typed content: {content[:50]}...")

                            # Find and click the Post button
                            post_submit_selectors = [
                                'button:has-text("Post")',
                                '[aria-label="Post"]',
                                'button[data-control-name="compose-submit"]'
                            ]

                            for selector in post_submit_selectors:
                                try:
                                    submit_button = page.query_selector(selector)
                                    if submit_button and submit_button.is_visible(timeout=2000):
                                        submit_button.click(timeout=5000)
                                        logger.info("Post submitted!")
                                        
                                        # Wait for confirmation
                                        time.sleep(3)
                                        return True
                                except:
                                    continue

                            logger.warning("Could not find Post button")
                            return False

                        else:
                            logger.error("Editor not found")
                            return False

                    except PlaywrightTimeout:
                        logger.error("Timeout interacting with editor")
                        return False

                finally:
                    browser.close()

        except Exception as e:
            logger.error(f"LinkedIn post error: {e}")
            return False

        return False


def main():
    parser = argparse.ArgumentParser(description="Post to LinkedIn")
    parser.add_argument("--content", "-c", required=True, help="Post content")
    parser.add_argument("--hashtags", "-t", nargs="+", default=[], help="Hashtags")
    parser.add_argument("--visible", "-v", action="store_true", help="Show browser")

    args = parser.parse_args()

    print("=" * 50)
    print("LinkedIn Poster - Silver Tier")
    print("=" * 50)

    # Format content with line breaks
    content = args.content.replace("\\n", "\n")

    poster = LinkedInPoster(headless=not args.visible)

    print(f"\nPosting to LinkedIn...")
    print(f"Content: {content[:100]}...")
    if args.hashtags:
        print(f"Hashtags: {args.hashtags}")

    success = poster.post(content, args.hashtags)

    if success:
        print("\n✓ Post published successfully!")
    else:
        print("\n✗ Post failed. Check logs for details.")
        print("You may need to re-login: python scripts/linkedin_login.py")


if __name__ == "__main__":
    main()
