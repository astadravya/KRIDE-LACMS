"""Fail if a tracked file looks like real client data.

The KRIDE workbooks contain personal data (owner names, phone numbers, bank
details) and must never enter the repository. ``.gitignore`` stops most of
them; this check is the second line of defence and runs in CI and as a
pre-commit hook, so a forced ``git add -f`` is still caught.

Usage::

    python -m scripts.check_no_client_data            # checks `git ls-files`
    python -m scripts.check_no_client_data a.xlsx b   # checks the given paths
"""

from __future__ import annotations

# Runs one fixed git command; no user input reaches the shell.
import subprocess  # nosec B404
import sys
from collections.abc import Iterable, Sequence
from pathlib import PurePosixPath

#: File types that client data arrives in (spreadsheets, office docs, dumps).
BLOCKED_SUFFIXES = frozenset(
    {
        ".xlsx", ".xlsm", ".xls", ".xlsb", ".ods", ".csv", ".tsv",
        ".docx", ".doc", ".pptx", ".ppt", ".pdf", ".dump", ".bak",
    }
)  # fmt: skip

#: The only folder where data-shaped files are allowed. Everything in it must
#: be generated, synthetic data.
SYNTHETIC_FIXTURES = PurePosixPath("tests/fixtures/synthetic")


def is_blocked(path: str) -> bool:
    """Return True if ``path`` has a client-data file type outside the synthetic folder."""
    posix = PurePosixPath(path.replace("\\", "/"))
    if posix.suffix.lower() not in BLOCKED_SUFFIXES:
        return False
    return SYNTHETIC_FIXTURES not in posix.parents


def find_violations(paths: Iterable[str]) -> list[str]:
    """Return the blocked paths, sorted, from ``paths``."""
    return sorted(p for p in paths if is_blocked(p))


def tracked_files() -> list[str]:
    """Return every file git tracks or has staged in the current repository."""
    result = subprocess.run(  # nosec B603 B607
        ["git", "ls-files", "--cached"],  # noqa: S607
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.splitlines()


def main(argv: Sequence[str] | None = None) -> int:
    """Check ``argv`` paths (or all tracked files) and return a process exit code."""
    args = list(sys.argv[1:] if argv is None else argv)
    violations = find_violations(args or tracked_files())
    if not violations:
        return 0
    print("Client-data guard: these files must not be committed:", file=sys.stderr)
    for path in violations:
        print(f"  {path}", file=sys.stderr)
    print(
        "Use synthetic data under tests/fixtures/synthetic/ instead. "
        "See docs/decisions/0006-synthetic-demo-data-only.md.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
