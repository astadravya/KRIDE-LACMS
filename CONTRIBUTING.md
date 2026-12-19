# Contributing

## Workflow

1. Create a branch from `main`: `feature/<short-name>` or `fix/<short-name>`.
2. **Write a failing test first** that describes the behaviour, citing the
   requirement section in its name or docstring (for example §3.12).
3. Write the smallest code that makes it pass, then refactor.
4. Run the checks locally (`pre-commit run --all-files` and `pytest`).
5. Open a pull request using the template. CI must be green and the owner
   must approve before it merges.
6. If the change alters a decision or a requirement, add a decision record
   in `docs/decisions/` and update `CHANGELOG.md`.

## Coding standards

- Python 3.12+, fully type-annotated; `mypy --strict` must pass.
- Ruff for lint and formatting (line length 100).
- Every public module, class and function has a docstring that says **why**,
  not just what.
- Business rules live in each module's `service.py` and are tested without
  HTTP or the browser.
- Configuration comes from environment variables; never hard-code paths,
  hosts or secrets.
- Money is stored as `Decimal`/`NUMERIC`, never float.
- Financial records are corrected by reversal entries, never deleted.

## Tests

- Name tests after the behaviour: `test_release_cannot_exceed_sanction`.
- Arrange / act / assert, one behaviour per test.
- Use only synthetic data; fixture files go in `tests/fixtures/synthetic/`.
- Coverage must stay at or above 90%; business rules should be fully covered.

## Commit messages

Use the imperative mood and reference the requirement or decision:
`Add release-over-sanction check (§3.12)`.
