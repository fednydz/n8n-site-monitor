# n8n on GitHub Actions — site monitor trial

Runs the n8n workflow in `data/workflow.json` every hour inside GitHub Actions,
so it works while the home computer is off. This is not a permanent n8n server:
no editor, no webhooks, each run starts n8n, executes once, then shuts down.

Workflow: Manual Trigger → checks https://mounirdjouida.com, the Blogger blog,
and https://mounirdjouida.yzz.me in parallel → email alert if any site does
not return 200 → also checks the blog feed and emails when a new article was
published within the last 75 minutes. It also checks the MO Cloud Browser
health endpoint and, on the first run after the daily Browser Run quota
reset (00:17 UTC = 01:17 Africa/Algiers), emails that the 10 free browser
minutes are back — only when the dashboard reports `configured: true`.

## Required repository secrets

- `SMTP_USER` — the Gmail address used for alerts
- `SMTP_PASSWORD` — Gmail app password (never commit it)

Schedule: minute 17 of every hour (UTC), plus manual `workflow_dispatch`.
