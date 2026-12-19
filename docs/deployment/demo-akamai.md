# Cloud demo on Akamai Cloud (Linode)

The demo runs the same Docker stack as production ([decision 0005](../decisions/0005-docker-packaging.md))
on one small Linode, with Caddy providing HTTPS ([decision 0010](../decisions/0010-demo-deployment-akamai.md)).
Every green CI run on `main` deploys automatically.

> **Synthetic data only.** Real KRIDE/KIADB data must never be loaded on the
> demo server ([decision 0006](../decisions/0006-synthetic-demo-data-only.md)).

```
GitHub (push to main) ─► CI green ─► Deploy demo workflow
        builds image ─► ghcr.io ─► SSH as `deploy` ─► docker compose up
Browser ─HTTPS─► Caddy (80/443) ─► app (127.0.0.1:8000) ─► PostgreSQL (internal only)
```

## One-time setup (repository owner)

Secrets are created and stored by you. **Never paste a private key, password
or token into chat, an issue or a commit.**

### 1. Make a deploy key on your computer

PowerShell or a terminal:

```bash
ssh-keygen -t ed25519 -f lacms_demo_deploy -C lacms-demo-deploy -N ""
```

This makes `lacms_demo_deploy` (private, stays secret) and
`lacms_demo_deploy.pub` (public, safe to paste into the server setup).

### 2. Create the Linode (this starts billing)

In [Akamai Cloud Manager](https://cloud.linode.com) → **Create → Linode**:

| Field | Value |
|---|---|
| Image | Ubuntu 24.04 LTS |
| Region | Mumbai (`ap-west`) or Chennai (`in-maa`) |
| Plan | Shared CPU → **Nanode 1 GB** (about US$5/month; covered by the trial credit) |
| Label | `lacms-demo` |
| Root password | a long random password; store it in your password manager |
| Add User Data | paste [`deploy/demo/cloud-init.yaml`](../../deploy/demo/cloud-init.yaml), replacing the `REPLACE` line with the contents of `lacms_demo_deploy.pub` |

Optional but recommended: attach a **Cloud Firewall** allowing inbound TCP 22,
80 and 443 only (free).

Wait about five minutes for setup to finish. Then note:

- the **IPv4 address** (Network tab), and
- the **reverse DNS name**, like `172-105-12-34.ip.linodeusercontent.com`.
  This is the demo's web address unless you point your own domain at the IP.

Check you can log in: `ssh -i lacms_demo_deploy deploy@<IPv4>`, then
`docker --version`. Type `exit`.

### 3. Record the server's host key

```bash
ssh-keyscan -t ed25519 <IPv4>
```

Copy the whole output line. The deploy refuses any server whose key differs.

### 4. Add secrets and variables in GitHub

**Settings → Environments → New environment** → name it `demo`. Under
*Deployment branches* choose **Selected branches** → `main`. Add these
**environment secrets**:

| Secret | Value |
|---|---|
| `DEMO_SSH_HOST` | the IPv4 address |
| `DEMO_SSH_KNOWN_HOSTS` | the line from step 3 |
| `DEMO_SSH_PRIVATE_KEY` | full contents of `lacms_demo_deploy` (the private file) |
| `POSTGRES_PASSWORD` | a new random value* |
| `LACMS_SECRET_KEY` | a new random value* |
| `LACMS_ADMIN_PASSWORD` | the demo admin's password, at least 12 characters |

\* Generate each with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

Then **Settings → Secrets and variables → Actions → Variables → New repository variable**:

| Variable | Value |
|---|---|
| `DEMO_DOMAIN` | the reverse DNS name (or your own domain) |
| `DEMO_DEPLOY_ENABLED` | `true` |

After this, delete the local private key file or keep it only in a password
manager.

### 5. Deploy

Merging to `main` deploys automatically once CI is green. To deploy now:
**Actions → Deploy demo → Run workflow**. Then open `https://<DEMO_DOMAIN>`
and log in as `admin` with `LACMS_ADMIN_PASSWORD`.

## Day-to-day

| Task | How |
|---|---|
| See what is running | `ssh deploy@<IPv4>` then `cd lacms && docker compose -f compose.yaml -f compose.demo.yaml ps` |
| Logs | `... logs -f app` |
| Stop deploys | set `DEMO_DEPLOY_ENABLED` to `false` |
| Roll back | **Actions → Deploy demo**, re-run an older successful run |
| Stop paying | delete the Linode in Cloud Manager (a powered-off Linode is still billed) |

## Changing a secret

Update it in the `demo` environment and run the deploy. `POSTGRES_PASSWORD`
is fixed when the database is first created: changing it later needs a manual
`ALTER USER` on the server, so treat it as permanent for the demo's life.
