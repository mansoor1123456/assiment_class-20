#!/usr/bin/env python3
"""
Approval Manager - Create and manage approval requests
"""

import json
from pathlib import Path
from datetime import datetime, timedelta

VAULT_PATH = Path(__file__).parent.parent
PENDING_APPROVAL = VAULT_PATH / "Pending_Approval"


class ApprovalManager:
    """Manage approval requests."""

    def __init__(self):
        PENDING_APPROVAL.mkdir(parents=True, exist_ok=True)

    def create_request(self, action: str, **kwargs) -> Path:
        """Create an approval request file."""
        timestamp = datetime.now()
        safe_action = "".join(c if c.isalnum() else "_" for c in action[:20])
        filename = f"{safe_action.upper()}_{timestamp.strftime('%Y%m%d_%H%M%S')}.md"
        filepath = PENDING_APPROVAL / filename

        # Build metadata
        metadata = {
            "type": "approval_request",
            "action": action,
            "created": timestamp.isoformat(),
            "expires": (timestamp + timedelta(days=1)).isoformat(),
            "status": "pending",
            **kwargs
        }

        # Build content
        content = f"---\n"
        for key, value in metadata.items():
            content += f"{key}: {value}\n"
        content += f"---\n\n"

        content += f"## Action: {action}\n\n"

        # Add details based on action type
        if action == "send_email":
            content += f"**To:** {kwargs.get('to', 'N/A')}\n"
            content += f"**Subject:** {kwargs.get('subject', 'N/A')}\n\n"
            content += f"## Body\n\n{kwargs.get('body', '')}\n\n"

        elif action == "payment":
            content += f"**Amount:** ${kwargs.get('amount', 'N/A')}\n"
            content += f"**Recipient:** {kwargs.get('recipient', 'N/A')}\n"
            content += f"**Reason:** {kwargs.get('reason', 'N/A')}\n\n"

        elif action == "social_post":
            content += f"**Platform:** {kwargs.get('platform', 'N/A')}\n"
            content += f"**Content:** {kwargs.get('content', 'N/A')}\n\n"

        else:
            content += f"## Details\n\n"
            for key, value in kwargs.items():
                content += f"- **{key}:** {value}\n"
            content += "\n"

        content += "---\n"
        content += "**To Approve:** Move this file to /Approved folder\n\n"
        content += "**To Reject:** Move this file to /Rejected folder\n\n"
        content += "*Created by Approval Manager*\n"

        filepath.write_text(content, encoding="utf-8")
        return filepath


def main():
    """CLI for creating approval requests."""
    import argparse

    parser = argparse.ArgumentParser(description="Create approval request")
    parser.add_argument("--action", "-a", required=True, help="Action type")
    parser.add_argument("--to", help="Recipient (for email)")
    parser.add_argument("--subject", "-s", help="Subject (for email)")
    parser.add_argument("--body", "-b", help="Body text")
    parser.add_argument("--amount", help="Amount (for payments)")
    parser.add_argument("--recipient", "-r", help="Recipient (for payments)")

    args = parser.parse_args()

    manager = ApprovalManager()

    kwargs = {}
    if args.to:
        kwargs["to"] = args.to
    if args.subject:
        kwargs["subject"] = args.subject
    if args.body:
        kwargs["body"] = args.body
    if args.amount:
        kwargs["amount"] = args.amount
    if args.recipient:
        kwargs["recipient"] = args.recipient

    filepath = manager.create_request(args.action, **kwargs)
    print(f"✓ Approval request created: {filepath}")


if __name__ == "__main__":
    main()
