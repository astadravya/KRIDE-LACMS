"""User creation, roles and login rules (v1.1 §3.1, §10)."""

from datetime import datetime, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from lacms.accounts import service as accounts
from lacms.accounts.models import Role
from lacms.accounts.roles import RoleName
from lacms.audit.models import AuditLog
from tests.conftest import TEST_PASSWORD, make_user


def test_all_roles_from_the_requirements_are_seeded_by_migration(db: Session) -> None:
    names = set(db.scalars(select(Role.name)))

    assert names == {role.value for role in RoleName}


def test_create_user_stores_only_a_password_hash(db: Session) -> None:
    user = make_user(db)

    assert user.password_hash.startswith("$argon2id$")
    assert TEST_PASSWORD not in user.password_hash


def test_create_user_assigns_roles(db: Session) -> None:
    user = make_user(db, roles=(RoleName.FINANCE, RoleName.AUDITOR))

    assert user.role_names == {RoleName.FINANCE, RoleName.AUDITOR}
    assert user.has_any_role(RoleName.AUDITOR)
    assert not user.has_any_role(RoleName.ADMIN)


def test_usernames_are_case_insensitive_and_unique(db: Session) -> None:
    make_user(db, username="Officer")

    with pytest.raises(accounts.UsernameTakenError):
        make_user(db, username="OFFICER")


def test_create_user_is_audited(db: Session) -> None:
    user = make_user(db)

    event = db.scalars(select(AuditLog).where(AuditLog.action == "user.create")).one()
    assert event.entity_id == str(user.id)
    assert "password_hash" not in (event.new_values or {})


def test_create_user_rejects_a_short_password(db: Session) -> None:
    with pytest.raises(accounts.WeakPasswordError):
        accounts.create_user(
            db, username="x", full_name="X", password="short", roles=(), organisation="KRIDE"
        )


def test_authenticate_with_correct_password(db: Session, now: datetime) -> None:
    make_user(db, username="officer")

    user = accounts.authenticate(db, "OFFICER", TEST_PASSWORD, now=now)

    assert user is not None
    assert user.username == "officer"
    assert user.last_login_at == now


def test_authenticate_rejects_wrong_password(db: Session, now: datetime) -> None:
    user = make_user(db)

    assert accounts.authenticate(db, user.username, "wrong", now=now) is None
    assert user.failed_login_count == 1


def test_authenticate_rejects_unknown_user(db: Session, now: datetime) -> None:
    assert accounts.authenticate(db, "nobody", TEST_PASSWORD, now=now) is None


def test_authenticate_rejects_inactive_user(db: Session, now: datetime) -> None:
    user = make_user(db, is_active=False)

    assert accounts.authenticate(db, user.username, TEST_PASSWORD, now=now) is None


def test_account_locks_after_repeated_failures(db: Session, now: datetime) -> None:
    user = make_user(db)
    for _ in range(accounts.MAX_FAILED_LOGINS):
        accounts.authenticate(db, user.username, "wrong", now=now)

    # Even the right password is refused while the lock lasts.
    assert accounts.authenticate(db, user.username, TEST_PASSWORD, now=now) is None
    assert user.locked_until == now + accounts.LOCKOUT


def test_lock_expires(db: Session, now: datetime) -> None:
    user = make_user(db)
    for _ in range(accounts.MAX_FAILED_LOGINS):
        accounts.authenticate(db, user.username, "wrong", now=now)

    later = now + accounts.LOCKOUT + timedelta(seconds=1)
    assert accounts.authenticate(db, user.username, TEST_PASSWORD, now=later) is not None
    assert user.failed_login_count == 0
    assert user.locked_until is None


def test_login_attempts_are_audited(db: Session, now: datetime) -> None:
    user = make_user(db)
    accounts.authenticate(db, user.username, "wrong", now=now)
    accounts.authenticate(db, user.username, TEST_PASSWORD, now=now)
    accounts.authenticate(db, "nobody", "wrong", now=now)

    actions = list(
        db.scalars(
            select(AuditLog.action).where(AuditLog.action.like("login.%")).order_by(AuditLog.id)
        )
    )
    assert actions == ["login.failure", "login.success", "login.failure"]
