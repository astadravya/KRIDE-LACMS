# On-prem production (outline)

Production runs on KRIDE-approved servers ([decision 0004](../decisions/0004-cloud-demo-first-on-prem-production.md))
with the same image and `compose.yaml` as the demo. The full runbook is
written once KRIDE confirms the server, OS and backup arrangements.

1. Install Docker Engine with the Compose plugin.
2. Copy `compose.yaml` and a `.env` with `POSTGRES_PASSWORD`,
   `LACMS_SECRET_KEY` and `LACMS_IMAGE` (an image built from a tagged release).
3. `docker compose up -d`. The app listens on `127.0.0.1:8000` only.
4. Put Nginx in front for HTTPS using [`deploy/nginx/lacms.conf`](../../deploy/nginx/lacms.conf)
   and KRIDE's certificate.
5. Create the first administrator:
   `LACMS_NEW_USER_PASSWORD=... docker compose exec -T -e LACMS_NEW_USER_PASSWORD app lacms create-user --username admin --full-name "..." --role admin`

Open items before go-live: backups and restore test, log retention, monitoring,
security hardening review (v1.1 §13).
