# 0004. Run the demo in the cloud first; production will be on-premises

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G

## Context

KRIDE wants production on its own premises (v1.1 deployment target:
KRIDE-approved on-prem Windows/Linux). For the demo and testing phase they
want something reachable quickly, without waiting for on-prem servers.

## Decision

- Stand up a small cloud environment for demo and testing first.
- Akamai Cloud (Linode) is the leading candidate because of its trial credit;
  the provider is **not yet final** and will get its own decision record in
  step 2.
- Nothing in the code may depend on a specific cloud: configuration comes from
  environment variables, files live behind a storage interface, and the app
  runs as a container (see [0005](0005-docker-packaging.md)).
- Only synthetic data is used in the cloud (see
  [0006](0006-synthetic-demo-data-only.md)).

## Consequences

- Moving to on-prem later means running the same container image with a
  different `.env`, not rewriting code.
- No managed-cloud-only services (proprietary queues, serverless functions)
  in v1.

## Alternatives considered

- On-prem from the start: blocks the demo on client infrastructure.
- Free-tier platform hosting (PaaS): faster start but harder to mirror the
  later on-prem setup.
