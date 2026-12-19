# 0005. Package and run the application with Docker

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G

## Context

Development is on Windows, the demo runs on a Linux cloud VM and production
will run on KRIDE servers. Differences between these machines are a common
source of "works on my machine" defects.

## Decision

Ship LACMS as a Docker image, with Docker Compose bringing up the app,
PostgreSQL and the Nginx reverse proxy. The same image runs in CI, the cloud
demo and on-prem production; only environment variables differ.

The Dockerfile and Compose files are added in step 2 (deployment), not in this
baseline.

## Consequences

- Developers need Docker Desktop (Windows) or Docker Engine (Linux).
- The app must read all configuration from the environment and log to stdout.

## Alternatives considered

- Bare Python virtualenv on each server: harder to reproduce and upgrade.
