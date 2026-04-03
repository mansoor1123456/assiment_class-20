# Quick Reference Card - Silver Tier

## 🚀 Quick Start Commands

### Start All Watchers
```bash
cd scripts
start-all-watchers.bat
```

### Stop All Watchers
```bash
stop-watcher.bat
```

---

## 📧 Gmail Setup

```bash
# First time auth
python gmail_auth.py

# Start watcher
python gmail_watcher.py
# OR
gmail-watcher.bat
```

**Check Interval:** 120 seconds  
**Priority Keywords:** urgent, asap, invoice, payment, help, pricing, quote

---

## 💬 WhatsApp Setup

```bash
# First time login (QR scan)
python whatsapp_login.py

# Start watcher
python whatsapp_watcher.py
# OR
whatsapp-watcher.bat
```

**Check Interval:** 30 seconds  
**Priority Keywords:** urgent, asap, invoice, payment, help, pricing, quote, buy, purchase

---

## 💼 LinkedIn Setup

```bash
# First time login
python linkedin_login.py

# Start watcher
python linkedin_watcher.py
# OR
linkedin-watcher.bat

# Post update
python linkedin_post.py -c "Your content" -t hashtag1 hashtag2
```

**Check Interval:** 300 seconds (5 minutes)

---

## 📋 Common Tasks

### Check System Health
```bash
python health_check.py
```

### Generate Daily Briefing
```bash
python daily_briefing.py
```

### Create Plans from Tasks
```bash
python plan_creator.py --batch
```

### Post to LinkedIn
```bash
python linkedin_post.py -c "Excited about our new AI product!" -t AI Innovation
```

---

## 📁 Folder Quick Links

| Folder | Purpose |
|--------|---------|
| `Inbox/` | Raw incoming items |
| `Needs_Action/` | New tasks |
| `In_Progress/` | Active work |
| `Plans/` | Strategic plans |
| `Done/` | Completed |
| `Pending_Approval/` | Awaiting approval |
| `Approved/` | Ready to execute |
| `Logs/` | System logs |

---

## 🔧 Troubleshooting

### Gmail Auth Issues
```bash
del scripts\credentials\token.json
python gmail_auth.py
```

### WhatsApp Session Expired
```bash
rmdir /s /q scripts\whatsapp_session
python whatsapp_login.py
```

### LinkedIn Session Expired
```bash
rmdir /s /q scripts\linkedin_session
python linkedin_login.py
```

### Check Logs
```bash
type Logs\gmail_watcher.log
type Logs\whatsapp_watcher.log
type Logs\linkedin_watcher.log
```

---

## 📊 Status Commands

### Watcher Status
```bash
python watcher.py --status
```

### Health Check
```bash
python health_check.py
```

### View Dashboard
Open `Dashboard.md` in Obsidian

---

## 🎯 Workflow Summary

```
Email/Message → Watcher → Needs_Action/ → Plan → In_Progress/ → 
Pending_Approval/ → Approved/ → Execute → Done/
```

---

## ⚙️ Configuration Files

| File | Purpose |
|------|---------|
| `scripts/.env` | Environment variables |
| `scripts/credentials/credentials.json` | Gmail OAuth |
| `scripts/credentials/token.json` | Gmail token |
| `scripts/whatsapp_session/` | WhatsApp session |
| `scripts/linkedin_session/` | LinkedIn session |

---

## 📞 Emergency Stop

**Stop all watchers:**
- Press `Ctrl+C` in each watcher window
- Or close all watcher windows

**Clear pending tasks:**
```bash
del Needs_Action\*.md
```

**Reset all sessions:**
```bash
del scripts\credentials\token.json
rmdir /s /q scripts\whatsapp_session
rmdir /s /q scripts\linkedin_session
```

---

## 📚 Documentation

- [[README]] - Full documentation
- [[SETUP_GUIDE]] - Step-by-step setup
- [[Company_Handbook]] - Workflows
- [[Dashboard]] - Live status

---

**Quick Tip:** Pin `Dashboard.md` in Obsidian for easy monitoring!
