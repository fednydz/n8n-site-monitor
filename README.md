# n8n on GitHub Actions — site monitor trial

Runs the n8n workflow in `data/workflow.json` every hour inside GitHub Actions,
so it works while the home computer is off. This is not a permanent n8n server:
no editor, no webhooks, each run starts n8n, executes once, then shuts down.

Workflow: Manual Trigger → HTTP Request https://mounirdjouida.com →
If statusCode != 200 → Send an Email (Gmail SMTP).

## Required repository secrets

- `SMTP_USER` — the Gmail address used for alerts
- `SMTP_PASSWORD` — Gmail app password (never commit it)

Schedule: minute 17 of every hour (UTC), plus manual `workflow_dispatch`.
