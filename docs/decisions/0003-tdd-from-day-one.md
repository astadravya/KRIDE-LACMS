# 0003. Test-driven development from day one, enforced by CI

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G

## Context

LACMS handles statutory workflow and public money (demand, sanction, release,
disbursement, court deposit). A change that silently breaks an existing flow
is costly. The client wants every change tracked and breaking changes stopped
before they merge.

## Decision

- Work test-first: write a failing test, make it pass, then refactor.
- Use **pytest** with **pytest-cov**. The build fails if total line and branch
  coverage drops below **90%** (`--cov-fail-under=90` in `pyproject.toml`).
- Pytest treats warnings as errors, so deprecations are fixed when they appear.
- GitHub Actions runs on every pull request: tests with coverage, Ruff lint
  and format check, strict mypy, Bandit and pip-audit security scans, and the
  client-data guard.
- `main` is protected: a pull request cannot merge unless every check passes
  and the owner has approved it (see
  [`docs/development/branch-protection.md`](../development/branch-protection.md)).

## Consequences

- Every behaviour has a test that names it; tests double as documentation.
- 90% is a floor, not a target. Business rules (financial limits, workflow
  transitions, access control) are expected to be covered fully.
- Database-backed tests will run against a real PostgreSQL service in CI once
  the schema lands (step 2+), not against SQLite, so behaviour matches
  production.

## Alternatives considered

- 100% coverage gate: encourages low-value tests for glue code.
- Tests added after features: misses the "prevent breaking changes" goal.
