"""The command-line tool creates the first admin without exposing the password."""

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from lacms import cli
from lacms.accounts.models import User
from lacms.accounts.roles import RoleName


def test_create_user_reads_password_from_environment(
    db: Session, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("LACMS_NEW_USER_PASSWORD", "Synthetic-Admin-Pass-1")

    code = cli.main(
        ["create-user", "--username", "admin", "--full-name", "Demo Admin", "--role", "admin"],
        session=db,
    )

    assert code == 0
    user = db.scalars(select(User).where(User.username == "admin")).one()
    assert user.role_names == {RoleName.ADMIN}
    out = capsys.readouterr().out
    assert "Created user admin" in out
    assert "Synthetic-Admin-Pass-1" not in out


def test_create_user_is_idempotent(
    db: Session, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("LACMS_NEW_USER_PASSWORD", "Synthetic-Admin-Pass-1")
    args = ["create-user", "--username", "admin", "--full-name", "Demo Admin", "--role", "admin"]
    cli.main(args, session=db)

    code = cli.main(args, session=db)

    assert code == 0
    assert "already exists" in capsys.readouterr().out


def test_create_user_without_password_fails(
    db: Session, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("LACMS_NEW_USER_PASSWORD", raising=False)

    code = cli.main(["create-user", "--username", "x", "--full-name", "X"], session=db)

    assert code == 2
    assert "LACMS_NEW_USER_PASSWORD" in capsys.readouterr().err
