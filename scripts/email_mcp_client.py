#!/usr/bin/env python3
"""
Email MCP Client - Silver Tier
CLI client for email operations.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

VAULT_PATH = Path(__file__).parent.parent
MCP_SERVER = VAULT_PATH / "scripts" / "email_mcp_server.py"


def call_mcp(tool: str, params: dict) -> dict:
    """Call MCP server with tool and params."""
    request = {"tool": tool, "params": params}

    result = subprocess.run(
        [sys.executable, str(MCP_SERVER)],
        input=json.dumps(request) + "\n",
        capture_output=True,
        text=True
    )

    if result.stdout:
        return json.loads(result.stdout)
    else:
        return {"error": result.stderr}


def main():
    parser = argparse.ArgumentParser(description="Email MCP Client")
    subparsers = parser.add_subparsers(dest="command", help="Command")

    # Send command
    send_parser = subparsers.add_parser("send", help="Send email")
    send_parser.add_argument("--to", required=True, help="Recipient email")
    send_parser.add_argument("--subject", required=True, help="Email subject")
    send_parser.add_argument("--body", required=True, help="Email body")

    # Draft command
    draft_parser = subparsers.add_parser("draft", help="Create draft")
    draft_parser.add_argument("--to", required=True, help="Recipient email")
    draft_parser.add_argument("--subject", required=True, help="Email subject")
    draft_parser.add_argument("--body", required=True, help="Email body")

    # Approval command
    approval_parser = subparsers.add_parser("request", help="Create approval request")
    approval_parser.add_argument("--to", required=True, help="Recipient email")
    approval_parser.add_argument("--subject", required=True, help="Email subject")
    approval_parser.add_argument("--body", required=True, help="Email body")

    args = parser.parse_args()

    if args.command == "send":
        result = call_mcp("send_email", {
            "to": args.to,
            "subject": args.subject,
            "body": args.body
        })
        if result.get("success"):
            print(f"✓ Email sent! Message ID: {result.get('message_id')}")
        else:
            print(f"✗ Failed: {result.get('error')}")

    elif args.command == "draft":
        result = call_mcp("draft_email", {
            "to": args.to,
            "subject": args.subject,
            "body": args.body
        })
        if result.get("success"):
            print(f"✓ Draft created! Draft ID: {result.get('draft_id')}")
        else:
            print(f"✗ Failed: {result.get('error')}")

    elif args.command == "request":
        result = call_mcp("create_approval_request", {
            "to": args.to,
            "subject": args.subject,
            "body": args.body
        })
        if result.get("success"):
            print(f"✓ Approval request created: {result.get('file')}")
        else:
            print(f"✗ Failed: {result.get('error')}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
