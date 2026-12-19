"""The client-data guard must block real workbooks and allow synthetic fixtures."""

import subprocess

import pytest
from scripts import check_no_client_data as guard


@pytest.mark.parametrize(
    "path",
    [
        "C2 Valuers Data Sheet 2.xlsx",
        "data/BSTP_LAQ_Workflow.XLSX",
        "docs/requirements/KRIDE_LACMS_v1.1.docx",
        "exports/owners.csv",
        "backups/lacms.dump",
        "tests/fixtures/real/c1.xlsx",
        r"windows\path\C4.xlsx",
    ],
)
def test_blocks_client_data_file_types(path: str) -> None:
    assert guard.is_blocked(path)


@pytest.mark.parametrize(
    "path",
    [
        "tests/fixtures/synthetic/c1_sample.xlsx",
        "tests/fixtures/synthetic/nested/owners.csv",
        "src/lacms/main.py",
        "README.md",
        "docs/decisions/0001-record-architecture-decisions.md",
    ],
)
def test_allows_code_docs_and_synthetic_fixtures(path: str) -> None:
    assert not guard.is_blocked(path)


def test_find_violations_returns_only_blocked_paths_sorted() -> None:
    paths = ["b.xlsx", "README.md", "a.csv", "tests/fixtures/synthetic/ok.csv"]

    assert guard.find_violations(paths) == ["a.csv", "b.xlsx"]


def test_main_returns_zero_when_clean() -> None:
    assert guard.main(["README.md", "src/lacms/main.py"]) == 0


def test_main_returns_one_and_names_offending_file(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = guard.main(["C1 Valuers Data Sheet.xlsx"])

    assert exit_code == 1
    assert "C1 Valuers Data Sheet.xlsx" in capsys.readouterr().err


def test_main_without_arguments_checks_tracked_files(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(guard, "tracked_files", lambda: ["leak.xlsx"])

    assert guard.main([]) == 1


def test_tracked_files_reads_git_index(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(args=[], returncode=0, stdout="a.py\nb.md\n")

    monkeypatch.setattr("scripts.check_no_client_data.subprocess.run", fake_run)

    assert guard.tracked_files() == ["a.py", "b.md"]
