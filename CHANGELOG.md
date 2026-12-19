# Changelog

All notable changes are recorded here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Repository baseline: README, docs structure, requirement baseline v1.1,
  source document register and 11 open client questions.
- Decision log with records 0001–0008.
- Python project skeleton (`lacms` package, FastAPI `/health` endpoint).
- pytest with a 90% coverage gate; Ruff, strict mypy, Bandit and pip-audit.
- GitHub Actions CI, pull request template, CODEOWNERS, pre-commit hooks.
- Client-data guard (`.gitignore` rules and `scripts/check_no_client_data.py`).
- Branch-protection setup guide.
- Decision 0009: the repository is public (amends 0007).
- Application foundation (step 2): settings from environment, PostgreSQL with
  SQLAlchemy 2 and Alembic (migration 0001), users and six roles, Argon2id
  passwords, server-side sessions with idle/absolute expiry, account lockout,
  signed CSRF tokens, security headers, append-only audit log enforced by
  PostgreSQL triggers, Jinja2 + vendored Bootstrap 5.3.9 pages (login,
  dashboard, audit trail), `lacms` admin CLI.
- Docker image, `compose.yaml` (app + PostgreSQL), demo add-on with Caddy
  HTTPS, Nginx example for on-prem, local dev database compose file.
- CI: tests on PostgreSQL 18, Docker image smoke test. Deploy-demo workflow
  for Akamai Cloud, server cloud-init, deployment guides.
- Decisions 0010–0013 (proposed); open question Q12.
