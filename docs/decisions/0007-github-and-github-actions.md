# 0007. Host the code on GitHub and run CI with GitHub Actions

- **Status:** Accepted, amended by [0009](0009-public-repository.md) (repository is now public)
- **Date:** 2026-12-19
- **Decided by:** Vasu D G

## Context

The project needs version control (v1.1 §9 names Git), pull-request review
and automated checks. Free alternatives to GitHub (GitLab, Bitbucket, Gitea)
were considered.

## Decision

- Use a **private** GitHub repository: `astadravya/kride-lacms`.
- Use GitHub Actions for CI (`.github/workflows/ci.yml`).
- All changes go through pull requests into `main`; direct pushes to `main`
  are blocked by branch protection.

## Consequences

- GitHub Actions minutes on private repositories are limited on the free plan;
  CI is kept lean (one Python version, cached installs).
- If the client later mandates self-hosted source control, Git history moves
  as-is; only the workflow file needs porting.

## Alternatives considered

- GitLab.com: comparable features; no advantage for a one-owner project.
- Self-hosted Gitea: more to operate before there is any code.
