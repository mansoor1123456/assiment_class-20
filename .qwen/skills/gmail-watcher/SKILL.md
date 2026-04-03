---
name: gmail-watcher
description: |
  Gmail monitoring using Google Gmail API. Watches for new emails, filters by
  keywords/priority, and creates action files in Needs_Action folder. Use for
  email triage, lead capture, and communication monitoring.
---

# Gmail Watcher

Monitor Gmail inbox and create actionable tasks from new emails.

## Setup

### 1. Enable Gmail API
```bash
# Go to Google Cloud Console
# https://console.cloud.google.com/apis/library/gmail.googleapis.com
# Enable Gmail API for your project
```

### 2. Create Credentials
```bash
# Create OAuth 2.0 credentials
# Download credentials.json to scripts/credentials/
```

### 3. Install Dependencies
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### 4. First-Time Auth
```bash
python scripts/gmail_auth.py
# Opens browser, complete OAuth flow
# Token saved to scripts/credentials/token.json
```

## Usage

### Start Watcher
```bash
python scripts/gmail_watcher.py
```

### Configuration
Edit `scripts/config/gmail_config.json`:
```json
{
  "check_interval": 120,
  "keywords": ["urgent", "invoice", "payment", "asap"],
  "label_filter": "IMPORTANT",
  "max_results": 10
}
```

## Output Format

Creates files in `Needs_Action/`:
```markdown
---
type: email
from: client@example.com
subject: Invoice Request
received: 2026-01-07T10:30:00Z
priority: high
status: pending
---

## Email Content
{email snippet}

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
```

## Scripts

| Script | Purpose |
|--------|---------|
| `gmail_auth.py` | OAuth authentication |
| `gmail_watcher.py` | Main watcher loop |
| `gmail_test.py` | Test connection |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Auth failed | Delete token.json, re-run auth |
| API quota | Check Google Cloud quota settings |
| No emails | Verify label filter, check keywords |
