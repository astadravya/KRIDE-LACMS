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
