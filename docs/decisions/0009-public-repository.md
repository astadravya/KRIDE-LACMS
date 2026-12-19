# 0009. Make the repository public

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G
- **Amends:** [0007](0007-github-and-github-actions.md) (private repository)

## Context

CI on the private repository could not start: GitHub refused to run Actions
jobs because of an account billing block. Public repositories get GitHub
Actions minutes and branch protection at no cost.

## Decision

`astadravya/kride-lacms` is a **public** repository. Everything else in
[0007](0007-github-and-github-actions.md) stands: GitHub hosts the code,
GitHub Actions runs CI, and all changes reach `main` through pull requests.

## Consequences

- Anyone can read the code, documentation, decision records and the
  requirement baseline summary. Nothing confidential may be committed: no
  client documents or workbooks, no personal data, no secrets, no internal
  hostnames or credentials. [0006](0006-synthetic-demo-data-only.md) and the
  client-data guard already enforce the data part.
- Branch protection rules are enforced on the free plan, so `main` can be
  protected now ([guide](../development/branch-protection.md)).
- If the client later requires private hosting, the repository can be made
  private again or moved; record that as a new decision.

## Alternatives considered

- Keep the repository private and fix the billing block: delays CI and costs
  money for a demo-stage project.
