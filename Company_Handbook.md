# Company Handbook

## Overview
Personal AI Employee - Silver Tier Implementation

**Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

---

## Workflow

### Task Lifecycle

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌─────────────┐
│   Inbox/    │ ──► │Needs_Action/ │ ──► │  Plans/     │ ──► │In_Progress/ │
│  (Raw)      │     │  (New Task)  │     │  (Planning) │     │  (Active)   │
└─────────────┘     └──────────────┘     └─────────────┘     └─────────────┘
                                                                   │
                                                                   ▼
┌─────────────┐     ┌──────────────┐                              │
│   Logs/     │ ◄── │Pending_Appr. │ ◄────────────────────────────┘
│  (History)  │     │  (Approval)  │
└─────────────┘     └──────────────┘
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
       ┌─────────────┐          ┌─────────────┐
       │  Approved/  │          │  Rejected/  │
       │  (Execute)  │          │  (Cancel)   │
       └─────────────┘          └─────────────┘
              │
              ▼
       ┌─────────────┐
       │   Done/     │
       │  (Complete) │
       └─────────────┘
```

### Folder Structure

| Folder | Purpose | Auto-Update Status |
|--------|---------|-------------------|
| `Inbox/` | Raw incoming items, unprocessed | `pending` |
| `Needs_Action/` | Tasks requiring attention | `pending` |
| `In_Progress/` | Currently active work | `in_progress` |
| `Plans/` | Strategic plans and roadmaps | `planning` |
| `Done/` | Completed items | `completed` |
| `Logs/` | Activity and system logs | - |
| `Pending_Approval/` | Awaiting human approval | `pending_approval` |
| `Approved/` | Approved actions ready to execute | `approved` |
| `Rejected/` | Rejected actions | `rejected` |
| `Briefings/` | CEO morning briefings | - |
| `Templates/` | Note templates | - |

---

## Watchers (Senses)

Watchers are lightweight Python scripts that monitor external systems 24/7 and create action files when events occur.

### Gmail Watcher
- **Script:** `scripts/gmail_watcher.py`
- **Batch:** `scripts/gmail-watcher.bat`
- **Check Interval:** 120 seconds
- **Function:** Monitors Gmail inbox for unread emails, creates action files in `Needs_Action/`
- **Priority Keywords:** urgent, asap, invoice, payment, help, pricing, quote
- **Setup:** Run `python scripts/gmail_auth.py` first

### WhatsApp Watcher
- **Script:** `scripts/whatsapp_watcher.py`
- **Batch:** `scripts/whatsapp-watcher.bat`
- **Check Interval:** 30 seconds
- **Function:** Monitors WhatsApp Web for messages with urgent keywords
- **Priority Keywords:** urgent, asap, invoice, payment, help, pricing, quote, buy, purchase
- **Setup:** Run `python scripts/whatsapp_login.py` first (QR code scan)

### LinkedIn Watcher
- **Script:** `scripts/linkedin_watcher.py`
- **Batch:** `scripts/linkedin-watcher.bat`
- **Check Interval:** 300 seconds (5 minutes)
- **Function:** Monitors LinkedIn messages and notifications for business opportunities
- **Priority Keywords:** interested, opportunity, partnership, collaboration, hiring, project, proposal
- **Setup:** Run `python scripts/linkedin_login.py` first

### File System Watcher
- **Script:** `scripts/watcher.py`
- **Function:** Monitors folder changes, auto-updates Dashboard.md, moves files through workflow
- **Folders Monitored:** Inbox, Needs_Action, Plans, Done

### Approval Watcher
- **Script:** `scripts/approval_watcher.py`
- **Batch:** `scripts/approval-watcher.bat`
- **Function:** Monitors Pending_Approval folder, executes approved actions via MCP

---

## Actions (Hands)

### LinkedIn Poster
- **Script:** `scripts/linkedin_post.py`
- **Usage:** `python scripts/linkedin_post.py -c "Your post content" -t hashtag1 hashtag2`
- **Function:** Automatically posts business updates to LinkedIn

### Email MCP Server
- **Script:** `scripts/email_mcp_server.py`
- **Function:** Send emails and create drafts via Gmail API
- **HITL Pattern:** Creates approval requests for sensitive emails

---

## Human-in-the-Loop (HITL) Pattern

For sensitive actions (payments, sending emails, posting), the system uses an approval workflow:

### 1. AI Creates Approval Request
File created in `Pending_Approval/`:
```markdown
---
type: approval_request
action: send_email
to: client@example.com
subject: Project Proposal
created: 2026-03-04T10:00:00
status: pending
---

## Email Details

**To:** client@example.com
**Subject:** Project Proposal

## Body

[Email content here]

---
**To Approve:** Move this file to /Approved folder
**To Reject:** Move this file to /Rejected folder
```

### 2. Human Reviews
- Review the approval request file
- Move to `Approved/` to execute
- Move to `Rejected/` to cancel

### 3. System Executes
- Approval Watcher detects file in `Approved/`
- Executes the action via MCP
- Moves result to `Done/`
- Logs action in `Logs/`

---

## Guidelines

### Task Creation
1. Use templates from `Templates/` folder
2. Include proper YAML frontmatter
3. Set initial status to `pending`

### Task Processing
1. Check `Needs_Action/` folder first
2. Create plan in `Plans/` if complex
3. Move to `In_Progress/` when starting
4. Update status as you work
5. Move to `Done/` when complete

### Approval Workflow
1. Never execute sensitive actions without approval
2. Always create approval request file
3. Wait for human to move to `Approved/`
4. Log all actions in `Logs/`

### Logging
Log significant activities in `Logs/`:
- Watcher start/stop events
- Action file creation
- Approval executions
- Errors and recovery

---

## Hackathon Goals - Silver Tier

- [x] Set up task management system
- [x] Implement workflow automation
- [x] Create dashboard views
- [x] Gmail Watcher integration
- [x] WhatsApp Watcher integration
- [x] LinkedIn Watcher integration
- [x] LinkedIn Poster automation
- [x] Email MCP Server
- [x] Human-in-the-loop approval workflow
- [x] Plan creation with Claude reasoning
- [x] Scheduled tasks (Windows Task Scheduler / cron)
- [x] Health check monitoring
- [x] Daily CEO briefing generation

---

## Quick Reference

### Start All Watchers (Windows)
```batch
cd scripts
start gmail-watcher.bat
start whatsapp-watcher.bat
start linkedin-watcher.bat
start approval-watcher.bat
python watcher.py
```

### Generate Daily Briefing
```bash
python scripts/daily_briefing.py
```

### Check System Health
```bash
python scripts/health_check.py
```

### Create Plans from Tasks
```bash
python scripts/plan_creator.py --batch
```

### Post to LinkedIn
```bash
python scripts/linkedin_post.py -c "Excited to share our latest project!" -t innovation AI
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Gmail Watcher not starting | Run `python scripts/gmail_auth.py` |
| WhatsApp session expired | Run `python scripts/whatsapp_login.py` and scan QR |
| LinkedIn not logged in | Run `python scripts/linkedin_login.py` |
| Approval not executing | Check file moved to `Approved/` folder |
| Dashboard not updating | Ensure `watcher.py` is running |

---

*Last Updated: 2026-03-04*
