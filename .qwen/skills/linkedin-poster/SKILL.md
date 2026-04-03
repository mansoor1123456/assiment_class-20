---
name: linkedin-poster
description: |
  LinkedIn automation using Playwright. Create and schedule posts, auto-post
  business updates to generate leads and sales. Use for social media marketing,
  brand building, and lead generation.
---

# LinkedIn Poster

Automate LinkedIn posts for business promotion and lead generation.

## Setup

### 1. Install Dependencies
```bash
pip install playwright
playwright install chromium
```

### 2. Create Session Directory
```bash
mkdir -p scripts/linkedin_session
```

### 3. First-Time Login
```bash
python scripts/linkedin_login.py
# Opens browser, login to LinkedIn
# Session saved to scripts/linkedin_session/
```

## Usage

### Post to LinkedIn
```bash
python scripts/linkedin_post.py --content "Your post content here"
```

### Schedule Post
```bash
python scripts/linkedin_post.py --content "Your post" --schedule "2026-01-08 09:00"
```

### Configuration
Edit `scripts/config/linkedin_config.json`:
```json
{
  "session_path": "scripts/linkedin_session",
  "default_hashtags": ["#Business", "#AI", "#Automation"],
  "post_delay_seconds": 5,
  "headless": true
}
```

## Output Format

Logs posts to `Logs/linkedin_posts.log`:
```json
{
  "timestamp": "2026-01-07T10:30:00Z",
  "content": "Post text...",
  "status": "posted",
  "url": "https://linkedin.com/feed/update/..."
}
```

## Scripts

| Script | Purpose |
|--------|---------|
| `linkedin_login.py` | Initial login |
| `linkedin_post.py` | Create posts |
| `linkedin_scheduler.py` | Scheduled posts |

## Example: Business Update Post

```bash
python scripts/linkedin_post.py \
  --content "Excited to announce our new AI automation service! 
             Helping businesses save 85% on operational costs.
             DM for pricing." \
  --hashtags "#AI #Automation #Business"
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login failed | Re-run linkedin_login.py |
| Post button not found | LinkedIn UI changed, update selectors |
| Rate limited | Wait 24 hours, reduce posting frequency |

## Important Notes

- LinkedIn may detect automation - use sparingly
- Recommended: Max 3-5 posts per day
- Add delays between actions
- Consider using LinkedIn API for production
