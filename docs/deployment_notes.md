# Deployment Notes

## Current Setup

TeamWiki runs on a single VM (Ubuntu 22.04) in our internal cloud.

- The app runs behind Nginx as a reverse proxy
- SQLite database stored at `/var/data/teamwiki/wiki.db`
- We restart the app with `systemctl restart teamwiki`
- Logs go to `/var/log/teamwiki/app.log` (not rotated yet — disk filled up once in Jan)

## Deploying

1. SSH into the server
2. `cd /opt/teamwiki && git pull origin main`
3. `pip install -r requirements.txt` (if dependencies changed)
4. `systemctl restart teamwiki`

There's no staging environment. We test locally and then deploy to prod directly.

## Backups

@kai set up a cron job to copy the SQLite file to a backup directory nightly. It's at `/var/backups/teamwiki/`. Not tested restore from backup recently.

## Known Issues

- The app runs with `debug=True` in production (should fix this)
- No health check monitoring — we find out about outages when someone complains
- The secret key in production is the same default one from the code (oops)
