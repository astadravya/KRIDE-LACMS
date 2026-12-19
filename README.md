# KRIDE LACMS

**Land Acquisition & Compensation Management System** for KRIDE and KIADB.

LACMS tracks every property acquired for KRIDE's corridors, from
notification and valuation through award, KIADB demand, KRIDE fund release,
beneficiary payment or court deposit, to possession and final handover, with
a full audit trail and financial reconciliation.

> **Status:** Step 1, repository baseline. Only the project skeleton, CI
> quality gates and documentation exist. Requirement baseline:
> [v1.1](docs/requirements/baseline-v1.1.md).

## Quick start (local development)

Requires Python 3.12 or newer and Git.

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -e ".[dev]"
pre-commit install          # run checks before every commit

pytest                      # tests + coverage gate (>= 90%)
uvicorn lacms.main:app --reload
# open http://127.0.0.1:8000/health
```

## Checks every change must pass

These run in GitHub Actions on every pull request and block the merge if any
fails ([decision 0003](docs/decisions/0003-tdd-from-day-one.md)):

| Command | What it checks |
|---|---|
| `pytest` | All tests pass, no warnings, coverage at least 90% |
| `ruff check .` and `ruff format --check .` | Lint rules and formatting |
| `mypy` | Strict static types |
| `bandit -c pyproject.toml -r src scripts` and `pip-audit --skip-editable` | Insecure code and vulnerable dependencies |
| `python -m scripts.check_no_client_data` | No real client data files are tracked |

## Client data

**Never commit the client's workbooks, documents or any personal data.** Use
synthetic data only ([decision 0006](docs/decisions/0006-synthetic-demo-data-only.md)).
`.gitignore` and the client-data guard enforce this.

## Documentation

- [Requirements](docs/requirements/README.md): baseline v1.1, source register, open client questions
- [Decision log](docs/decisions/README.md): every project decision, one file each
- [Architecture](docs/architecture/overview.md): structure and code layout
- [Branch protection](docs/development/branch-protection.md): one-time GitHub setup
- [Contributing](CONTRIBUTING.md): TDD workflow and coding standards
- [Changelog](CHANGELOG.md)

## Licence

Proprietary. All rights reserved. Not for redistribution.
