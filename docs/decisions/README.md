# Decision log

One file per decision. Accepted records are never edited; a change of mind is
a new record that supersedes the old one. Start from
[`0000-template.md`](0000-template.md).

| # | Decision | Status | Date |
|---|---|---|---|
| [0001](0001-record-decisions.md) | Record every project decision as a numbered record | Accepted | 2026-12-19 |
| [0002](0002-requirement-baseline-v1-1.md) | Build the demo from the v1.1 requirements document | Accepted | 2026-12-19 |
| [0003](0003-tdd-from-day-one.md) | Test-driven development from day one, enforced by CI | Accepted | 2026-12-19 |
| [0004](0004-cloud-demo-first-on-prem-production.md) | Cloud demo first; on-prem production later | Accepted | 2026-12-19 |
| [0005](0005-docker-packaging.md) | Package and run with Docker | Accepted (amended by 0010) | 2026-12-19 |
| [0006](0006-synthetic-demo-data-only.md) | Only synthetic data in the repo and cloud demo | Accepted | 2026-12-19 |
| [0007](0007-github-and-github-actions.md) | GitHub for code, GitHub Actions for CI | Accepted (amended by 0009) | 2026-12-19 |
| [0008](0008-modular-monolith-stack.md) | Modular monolith on FastAPI, PostgreSQL, Jinja2 | Accepted | 2026-12-19 |
| [0009](0009-public-repository.md) | Make the repository public | Accepted | 2026-12-19 |
| [0010](0010-demo-deployment-akamai.md) | Deploy main automatically to one small Akamai Cloud server | Proposed | 2026-12-19 |
| [0011](0011-login-sessions-and-csrf.md) | Server-side sessions, account lockout, signed CSRF tokens | Proposed | 2026-12-19 |
| [0012](0012-append-only-audit-log.md) | One append-only audit log, enforced by the database | Proposed | 2026-12-19 |
| [0013](0013-tests-on-real-postgresql.md) | Run the test suite against real PostgreSQL | Proposed | 2026-12-19 |
