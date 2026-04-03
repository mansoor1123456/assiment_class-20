---
name: whatsapp-watcher
description: |
  WhatsApp Web monitoring using Playwright. Watches for new messages, filters
  by keywords, and creates action files in Needs_Action folder. Use for lead
  capture, customer support, and urgent message detection.
---

# WhatsApp Watcher

Monitor WhatsApp Web for new messages and create actionable tasks.

## Setup

### 1. Install Dependencies
```bash
pip install playwright
playwright install chromium
```

### 2. Create Session Directory
```bash
mkdir -p scripts/whatsapp_session
```

### 3. First-Time Login
```bash
python scripts/whatsapp_login.py
# Opens browser, scan QR code with WhatsApp
# Session saved to scripts/whatsapp_session/
```

## Usage

### Start Watcher
```bash
python scripts/whatsapp_watcher.py
```

### Configuration
Edit `scripts/config/whatsapp_config.json`:
```json
{
  "check_interval": 30,
  "keywords": ["urgent", "asap", "invoice", "payment", "help", "pricing"],
  "session_path": "scripts/whatsapp_session"
}
```

## Output Format

Creates files in `Needs_Action/`:
```markdown
---
type: whatsapp
from: +1234567890
received: 2026-01-07T10:30:00Z
priority: high
status: pending
---

## Message Content
Hey, can you send me the pricing info?

## Suggested Actions
- [ ] Reply with pricing details
- [ ] Forward to sales team
- [ ] Mark as processed

---
*Created by WhatsApp Watcher*
```

## Scripts

| Script | Purpose |
|--------|---------|
| `whatsapp_login.py` | Initial QR login |
| `whatsapp_watcher.py` | Main watcher loop |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| QR code expired | Re-run whatsapp_login.py |
| Session invalid | Delete session folder, re-login |
| No messages | Check WhatsApp Web is accessible |

## Important Notes

- Keep WhatsApp logged in on your phone
- Session may expire periodically - re-login when needed
- Respect WhatsApp's Terms of Service
- Rate limited to avoid detection
