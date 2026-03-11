# Daily Recipe Feature - Deployment Notes

This document explains how to set up and deploy the daily recipe notification feature.

---

## Overview

The daily recipe feature allows users to receive a daily recipe notification via Telegram. Users can subscribe or unsubscribe using bot commands `/daily_on` and `/daily_off`.

---

## Components

1. **Database**: `user_settings` table stores user preferences.
2. **Backend API**: 
   - `POST /me/settings` - Update user settings
   - `GET /daily-recipe/today` - Get today's recipe
3. **Bot Commands**: `/daily_on` and `/daily_off`
4. **Job Runner**: `app/jobs/send_daily_recipe.py` - Sends notifications

---

## Database Migration

Run the migration to create the `user_settings` table:

```bash
alembic upgrade head
```

---

## Manual Testing

### Test the job locally:

```bash
# Send today's recipe
python -m app.jobs.send_daily_recipe

# Send recipe for a specific date
python -m app.jobs.send_daily_recipe --date 2026-03-04
```

### Test bot commands:

1. Send `/daily_on` to your bot
2. Verify you receive a success message
3. Run the job manually (above)
4. Check if you received the daily recipe
5. Send `/daily_off` to unsubscribe

---

## Deployment Options

### Option 1: Render Cron Job (Recommended)

Render allows you to create scheduled jobs that run at specific times.

1. In Render Dashboard, create a new **Cron Job**.
2. Point to your repository.
3. Set **Root Directory** to `backend`.
4. Set **Schedule**: `0 9 * * *` (runs at 9:00 AM UTC daily).
5. Set **Command**: `python -m app.jobs.send_daily_recipe`
6. Add environment variables:
   - `DATABASE_URL`
   - `BOT_TOKEN`
   - `WEBAPP_URL` (e.g., `https://your-app.vercel.app`)

**Note**: Render's cron jobs may not be available on free plans. Check pricing.

---

### Option 2: GitHub Actions (Free)

Use GitHub Actions to run the job on a schedule.

Create `.github/workflows/daily_recipe.yml`:

```yaml
name: Daily Recipe Notification

on:
  schedule:
    - cron: '0 9 * * *'  # 9:00 AM UTC daily
  workflow_dispatch:  # Allow manual trigger

jobs:
  send-daily-recipe:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      
      - name: Run daily recipe job
        env:
          DATABASE_URL: ${{ secrets.DATABASE_URL }}
          BOT_TOKEN: ${{ secrets.BOT_TOKEN }}
          WEBAPP_URL: ${{ secrets.WEBAPP_URL }}
        run: |
          cd backend
          python -m app.jobs.send_daily_recipe
```

Add secrets in GitHub: Settings → Secrets → Actions:
- `DATABASE_URL`
- `BOT_TOKEN`
- `WEBAPP_URL`

---

### Option 3: External Cron Service

Use services like:
- **Cron-job.org** (free, up to 2 jobs)
- **EasyCron** (free tier available)
- **AWS EventBridge** (requires AWS setup)

Configure them to trigger the job via a webhook or SSH command.

---

### Option 4: Self-hosted Cron (Linux Server)

If you have a server with SSH access:

```bash
# Add to crontab
crontab -e

# Add this line (runs at 9:00 AM daily)
0 9 * * * cd /path/to/backend && python -m app.jobs.send_daily_recipe
```

Make sure environment variables are set in your shell profile or a `.env` file.

---

## Environment Variables

Ensure these are set for the job:

- `DATABASE_URL`: Your Postgres connection string
- `BOT_TOKEN`: Your Telegram bot token
- `WEBAPP_URL`: Your WebApp URL (e.g., `https://your-app.vercel.app`)

---

## Monitoring

- Check job logs for success/error counts.
- Monitor Telegram bot for delivery errors.
- Set up alerts if the job fails (e.g., using Sentry or similar services).

---

## Notes

- The job selects a deterministic recipe based on the date (same recipe for all users on the same day).
- Users with different language preferences (`ru` or `uz`) receive the recipe in their preferred language.
- The job will not spam users who haven't subscribed (`daily_recipe_enabled=false`).
