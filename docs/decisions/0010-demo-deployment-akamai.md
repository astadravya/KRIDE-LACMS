# 0010. Deploy main automatically to one small Akamai Cloud server

- **Status:** Proposed (accepted when the owner merges the step 2 PR)
- **Date:** 2026-12-19
- **Decided by:** Vasu D G (Akamai account and region preference); details proposed in step 2
- **Amends:** [0005](0005-docker-packaging.md): the demo uses Caddy instead of Nginx as its HTTPS proxy

## Context

The demo must be cheap, run in India, and stay in step with `main`
([0004](0004-cloud-demo-first-on-prem-production.md)). The owner has an Akamai
Cloud (Linode) account with trial credit. Production will later run on-prem
behind Nginx, so the demo must not depend on Akamai-only services.

## Decision

- One **Nanode 1 GB** Linode (Ubuntu 24.04) in Mumbai or Chennai, created by
  the owner in Cloud Manager and set up by `deploy/demo/cloud-init.yaml`.
- **Caddy** terminates HTTPS on the demo, with an automatic Let's Encrypt
  certificate for the Linode's reverse-DNS name. On-prem uses Nginx with the
  example in `deploy/nginx/`. Both only forward to the same app container.
- `deploy-demo.yml` runs after CI passes on `main`: builds the image, pushes it
  to GitHub Container Registry tagged with the commit SHA, then deploys over
  SSH as a non-root `deploy` user with a pinned host key.
- Secrets live only in the GitHub `demo` environment and in a mode-600 `.env`
  on the server. They travel over SSH stdin, never as command arguments.
- The app runs under **uvicorn** with worker processes (no gunicorn), which is
  enough at this scale and one less dependency.
- Deployment is off until the owner sets `DEMO_DEPLOY_ENABLED=true`.

## Consequences

- About US$5/month; the owner must delete the Linode to stop billing.
- Rollback is re-running an earlier deploy (images are kept per SHA).
- An Akamai API token is not needed; nothing in GitHub can create paid resources.

## Alternatives considered

- Nginx + certbot on the demo: more moving parts for the same result.
- Building on the server: needs more memory than a Nanode has to spare.
- Terraform/Linode API provisioning: overkill for one server, and would store
  a token able to create paid resources.
