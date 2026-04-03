---
name: email-mcp
description: |
  Email MCP server for sending emails via Gmail API. Provides tools for
 composing, drafting, and sending emails. Integrates with Human-in-the-Loop
 approval workflow for sensitive actions.
---

# Email MCP Server

MCP server for email operations using Gmail API.

## Setup

### 1. Enable Gmail API
```bash
# Go to Google Cloud Console
# https://console.cloud.google.com/apis/library/gmail.googleapis.com
# Enable Gmail API
```

### 2. Create Credentials
```bash
# Create OAuth 2.0 credentials (Desktop app)
# Download credentials.json to scripts/credentials/
```

### 3. Install Dependencies
```bash
pip install google-auth google-auth-oauthlib google-api-python-client
npm install -g @modelcontextprotocol/server-gmail
```

### 4. Configure MCP
Add to Claude Code MCP config:
```json
{
  "mcpServers": {
    "email": {
      "command": "python",
      "args": ["scripts/email_mcp_server.py"],
      "env": {
        "GMAIL_CREDENTIALS": "scripts/credentials/credentials.json"
      }
    }
  }
}
```

## Tools

| Tool | Description |
|------|-------------|
| `send_email` | Send an email |
| `draft_email` | Create a draft |
| `search_emails` | Search inbox |

## Usage

### Send Email
```bash
python scripts/email_mcp_client.py send \
  --to "recipient@example.com" \
  --subject "Invoice #123" \
  --body "Please find attached..."
```

### Draft Email
```bash
python scripts/email_mcp_client.py draft \
  --to "recipient@example.com" \
  --subject "Proposal" \
  --body "Here is the proposal..."
```

## Human-in-the-Loop

For sensitive actions, the MCP server creates approval files:
```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Invoice #123
status: pending
---

Move to /Approved to send.
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Auth failed | Re-run authentication |
| API quota | Check Google Cloud quota |
| MCP not connecting | Verify server is running |
