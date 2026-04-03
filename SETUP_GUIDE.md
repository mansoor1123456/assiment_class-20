# Silver Tier Setup Guide

## Complete Step-by-Step Setup for Personal AI Employee

**Estimated Time:** 30-45 minutes

---

## Prerequisites

Before starting, ensure you have:

- [ ] Windows 10/11 (or Linux/Mac with equivalent commands)
- [ ] Python 3.13+ installed
- [ ] Node.js v24+ LTS installed
- [ ] Obsidian installed
- [ ] Gmail account
- [ ] WhatsApp account (mobile)
- [ ] LinkedIn account

---

## Step 1: Install Python Dependencies

```bash
cd C:\Q-4\hackathon-0\silver_tier\scripts
pip install -r requirements.txt
```

**Expected Output:**
```
Successfully installed google-auth-2.x.x google-api-python-client-2.x.x playwright-1.x.x ...
```

---

## Step 2: Install Playwright Browsers

```bash
playwright install chromium
```

**Note:** This downloads ~300MB, may take a few minutes.

---

## Step 3: Setup Gmail API

### 3.1 Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Name: `ai-employee-gmail`
4. Click "Create"

### 3.2 Enable Gmail API

1. In your project, go to "APIs & Services" → "Library"
2. Search for "Gmail API"
3. Click on it and press "Enable"

### 3.3 Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Application type: **Desktop app**
4. Name: `AI Employee Gmail`
5. Click "Create"
6. Download the `credentials.json` file

### 3.4 Save Credentials

```bash
# Create credentials directory
mkdir credentials

# Move downloaded credentials.json
# Save the file to: C:\Q-4\hackathon-0\silver_tier\scripts\credentials\credentials.json
```

### 3.5 Authenticate Gmail

```bash
python gmail_auth.py
```

**What happens:**
1. Browser opens automatically
2. Login to your Google account
3. Grant permissions to the app
4. Token saved to `credentials/token.json`

**Expected Output:**
```
✓ Authentication successful!
Token saved to: scripts/credentials/token.json
```

---

## Step 4: Setup WhatsApp

### 4.1 Run WhatsApp Login

```bash
python whatsapp_login.py
```

**What happens:**
1. Browser opens to WhatsApp Web
2. QR code displayed
3. Open WhatsApp on your phone
4. Go to Settings → Linked Devices → Link a Device
5. Scan the QR code

### 4.2 Wait for Session Save

**Expected Output:**
```
✓ Session saved!
Session path: scripts/whatsapp_session
```

**Important:** Keep your phone connected to internet for WhatsApp Web to work.

---

## Step 5: Setup LinkedIn

### 5.1 Run LinkedIn Login

```bash
python linkedin_login.py
```

**What happens:**
1. Browser opens to LinkedIn
2. Login with your credentials
3. Wait for feed to load
4. Close browser when done

### 5.2 Session Saved

**Expected Output:**
```
✓ Session saved!
Session path: scripts/linkedin_session
```

**Note:** LinkedIn may require 2FA verification on first login.

---

## Step 6: Verify Installation

### 6.1 Check Health

```bash
python health_check.py
```

**Expected Output:**
```
✓ Python: OK
✓ Gmail credentials: OK
✓ WhatsApp session: OK
✓ LinkedIn session: OK
✓ All systems healthy!
```

### 6.2 Test Watchers Individually

**Gmail:**
```bash
python gmail_watcher.py
# Should start monitoring (Ctrl+C to stop)
```

**WhatsApp:**
```bash
python whatsapp_watcher.py
# Should start monitoring (Ctrl+C to stop)
```

**LinkedIn:**
```bash
python linkedin_watcher.py
# Should start monitoring (Ctrl+C to stop)
```

---

## Step 7: Start All Watchers

### Option A: Start All at Once (Recommended)

```bash
start-all-watchers.bat
```

This opens 5 separate windows:
- Gmail Watcher
- WhatsApp Watcher
- LinkedIn Watcher
- Approval Watcher
- File System Watcher

### Option B: Start Individual Watchers

Open separate terminals for each:

```bash
start gmail-watcher.bat
start whatsapp-watcher.bat
start linkedin-watcher.bat
start approval-watcher.bat
python watcher.py
```

---

## Step 8: Setup Obsidian

### 8.1 Open Vault

1. Open Obsidian
2. Click "Open folder as vault"
3. Select: `C:\Q-4\hackathon-0\silver_tier`

### 8.2 Verify Structure

You should see:
```
silver_tier/
├── Inbox/
├── Needs_Action/
├── In_Progress/
├── Plans/
├── Done/
├── Logs/
├── Pending_Approval/
├── Approved/
├── Rejected/
├── Briefings/
├── Templates/
├── scripts/
├── .qwen/
├── Dashboard.md
├── Company_Handbook.md
└── README.md
```

### 8.3 Open Dashboard

1. Click on `Dashboard.md`
2. You should see live status
3. Watcher status shows "Running"

---

## Step 9: Test the System

### 9.1 Send Test Email

1. Send an email to yourself with subject: "Test Invoice"
2. Wait 2 minutes
3. Check `Needs_Action/` folder
4. Should see: `EMAIL_Test_Invoice_*.md`

### 9.2 Send WhatsApp Message

1. Send WhatsApp message to yourself with: "urgent payment"
2. Wait 30 seconds
3. Check `Needs_Action/` folder
4. Should see: `WHATSAPP_*.md`

### 9.3 Generate Briefing

```bash
python daily_briefing.py
```

**Expected Output:**
```
✓ Briefing generated: Briefings/2026-03-04_Briefing.md
```

---

## Step 10: Setup Windows Task Scheduler (Optional)

### 10.1 Auto-Start on Boot

```bash
setup_windows_scheduler.bat
```

This creates scheduled tasks for:
- Daily Briefing at 8:00 AM
- Health Check every hour
- Watcher auto-start on login

### 10.2 Verify Tasks

1. Open Task Scheduler (taskschd.msc)
2. Look for "AI Employee" tasks
3. Should see:
   - `AI_Employee_Daily_Briefing`
   - `AI_Employee_Health_Check`
   - `AI_Employee_Watchers`

---

## Troubleshooting

### Issue: Gmail Authentication Fails

**Solution:**
```bash
# Delete old token
del scripts\credentials\token.json

# Re-run authentication
python gmail_auth.py
```

### Issue: WhatsApp QR Code Expires

**Solution:**
```bash
# Delete old session
rmdir /s /q scripts\whatsapp_session

# Re-login
python whatsapp_login.py
```

### Issue: LinkedIn Session Expired

**Solution:**
```bash
# Delete old session
rmdir /s /q scripts\linkedin_session

# Re-login
python linkedin_login.py
```

### Issue: Watchers Not Starting

**Check Python Path:**
```bash
python --version
# Should show: Python 3.13.x or higher
```

**Reinstall Dependencies:**
```bash
pip install -r requirements.txt --force-reinstall
```

### Issue: No Action Files Created

**Check Logs:**
```bash
# View latest logs
type Logs\gmail_watcher.log
type Logs\whatsapp_watcher.log
type Logs\linkedin_watcher.log
```

**Verify Keywords:**
- Email subject must contain keywords
- WhatsApp message must contain keywords
- LinkedIn notification must contain keywords

---

## Next Steps

### 1. Configure Qwen Code

```bash
# Add skills to Qwen Code
# Skills are in: .qwen/skills/
```

### 2. Create Your First Plan

```bash
python plan_creator.py --batch
```

### 3. Post to LinkedIn

```bash
python linkedin_post.py -c "Hello! Testing my AI Employee system." -t AI Automation
```

### 4. Review Dashboard

Open `Dashboard.md` in Obsidian to see:
- Task counts
- Watcher status
- Recent activity

---

## Support

### Documentation
- [[README]] - Main documentation
- [[Company Handbook]] - Workflow guidelines
- [[Dashboard]] - Live status

### Logs
- `Logs/gmail_watcher.log`
- `Logs/whatsapp_watcher.log`
- `Logs/linkedin_watcher.log`
- `Logs/watcher.log`

### Health Check
```bash
python health_check.py
```

---

## Checklist

Complete setup when all boxes checked:

- [ ] Python dependencies installed
- [ ] Playwright browsers installed
- [ ] Gmail credentials configured
- [ ] Gmail authentication successful
- [ ] WhatsApp session created
- [ ] LinkedIn session created
- [ ] All watchers start without errors
- [ ] Test email created action file
- [ ] Test WhatsApp created action file
- [ ] Dashboard shows correct counts
- [ ] Health check passes
- [ ] Obsidian vault opens correctly

---

**Setup Time:** [Record your time: ___ minutes]
**Date Completed:** _______________
**Notes:** _______________
