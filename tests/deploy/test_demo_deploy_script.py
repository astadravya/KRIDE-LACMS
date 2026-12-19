"""deploy/demo/deploy.sh keeps secrets out of process arguments and world-readable files.

The script runs with a stub ``docker`` that records every call, so no Docker
daemon or server is needed.
"""

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SECRETS = {
    "GH_TOKEN": "ghs_synthetic_token",
    "POSTGRES_PASSWORD": "synthetic-db-pass",
    "LACMS_SECRET_KEY": "synthetic-secret-key",
    "LACMS_ADMIN_PASSWORD": "Synthetic-Admin-Pass-1",
}
SETTINGS = {
    "GH_ACTOR": "someone",
    "LACMS_IMAGE": "ghcr.io/example/lacms:abc123",
    "LACMS_DOMAIN": "demo.example.test",
    **SECRETS,
}

STUB_DOCKER = """#!/usr/bin/env bash
echo "ARGS: $*" >> "$CALLS"
echo "ENV_ADMIN_PASSWORD_SET: ${LACMS_NEW_USER_PASSWORD:+yes}" >> "$CALLS"
cat > /dev/null
"""


@pytest.fixture
def deployed(tmp_path: Path) -> tuple[Path, str]:
    if shutil.which("bash") is None:  # pragma: no cover
        pytest.skip("bash not available")
    workdir = tmp_path / "lacms"
    workdir.mkdir()
    shutil.copy(REPO / "deploy/demo/deploy.sh", workdir / "deploy.sh")
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "docker").write_text(STUB_DOCKER)
    (bindir / "docker").chmod(0o755)
    calls = tmp_path / "calls.log"
    stdin = "".join(f"{k}={v}\n" for k, v in SETTINGS.items())

    subprocess.run(  # noqa: S603
        ["bash", str(workdir / "deploy.sh")],  # noqa: S607
        input=stdin,
        text=True,
        check=True,
        capture_output=True,
        env={**os.environ, "PATH": f"{bindir}:{os.environ['PATH']}", "CALLS": str(calls)},
    )
    return workdir, calls.read_text()


def test_env_file_is_private_and_complete(deployed: tuple[Path, str]) -> None:
    workdir, _ = deployed
    env_file = workdir / ".env"

    assert stat.S_IMODE(env_file.stat().st_mode) == 0o600
    content = env_file.read_text()
    assert "LACMS_IMAGE=ghcr.io/example/lacms:abc123" in content
    assert "POSTGRES_PASSWORD=synthetic-db-pass" in content
    # Registry token and admin password are used once and never stored.
    assert SECRETS["GH_TOKEN"] not in content
    assert SECRETS["LACMS_ADMIN_PASSWORD"] not in content


def test_no_secret_appears_in_any_command_line(deployed: tuple[Path, str]) -> None:
    _, calls = deployed
    arg_lines = [line for line in calls.splitlines() if line.startswith("ARGS:")]

    for secret in SECRETS.values():
        assert not any(secret in line for line in arg_lines), secret


def test_admin_password_reaches_create_user_through_the_environment(
    deployed: tuple[Path, str],
) -> None:
    _, calls = deployed
    lines = calls.splitlines()
    index = next(i for i, line in enumerate(lines) if "create-user" in line)

    assert lines[index + 1] == "ENV_ADMIN_PASSWORD_SET: yes"


def test_stack_is_pulled_started_and_registry_logged_out(deployed: tuple[Path, str]) -> None:
    _, calls = deployed

    assert "login ghcr.io -u someone --password-stdin" in calls
    assert "up -d --wait" in calls
    assert "logout ghcr.io" in calls
