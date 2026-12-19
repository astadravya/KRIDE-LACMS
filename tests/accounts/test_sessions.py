"""Server-side sessions with idle and absolute expiry (v1.1 §10)."""

import hashlib
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from lacms.accounts import service as accounts
from lacms.accounts.models import UserSession
from tests.conftest import make_user

IDLE = timedelta(minutes=30)
ABSOLUTE = timedelta(hours=8)


def test_session_token_is_stored_only_as_a_hash(db: Session, now: datetime) -> None:
    user = make_user(db)

    token = accounts.start_session(db, user, now=now)

    row = db.get(UserSession, hashlib.sha256(token.encode()).hexdigest())
    assert row is not None
    assert row.user_id == user.id
    assert token not in row.token_hash


def test_valid_session_resolves_to_its_user(db: Session, now: datetime) -> None:
    user = make_user(db)
    token = accounts.start_session(db, user, now=now)

    found = accounts.resolve_session(
        db, token, now=now + timedelta(minutes=5), idle=IDLE, absolute=ABSOLUTE
    )

    assert found is user


def test_activity_extends_the_idle_timeout(db: Session, now: datetime) -> None:
    user = make_user(db)
    token = accounts.start_session(db, user, now=now)

    accounts.resolve_session(
        db, token, now=now + timedelta(minutes=25), idle=IDLE, absolute=ABSOLUTE
    )

    found = accounts.resolve_session(
        db, token, now=now + timedelta(minutes=50), idle=IDLE, absolute=ABSOLUTE
    )
    assert found is user


def test_idle_session_expires(db: Session, now: datetime) -> None:
    user = make_user(db)
    token = accounts.start_session(db, user, now=now)

    found = accounts.resolve_session(
        db, token, now=now + IDLE + timedelta(seconds=1), idle=IDLE, absolute=ABSOLUTE
    )

    assert found is None


def test_session_has_an_absolute_lifetime(db: Session, now: datetime) -> None:
    user = make_user(db)
    token = accounts.start_session(db, user, now=now)
    t = now
    while t < now + ABSOLUTE:
        t += timedelta(minutes=20)
        accounts.resolve_session(db, token, now=t, idle=IDLE, absolute=ABSOLUTE)

    assert accounts.resolve_session(db, token, now=t, idle=IDLE, absolute=ABSOLUTE) is None


def test_unknown_or_empty_token_resolves_to_nobody(db: Session, now: datetime) -> None:
    assert accounts.resolve_session(db, "made-up", now=now, idle=IDLE, absolute=ABSOLUTE) is None
    assert accounts.resolve_session(db, None, now=now, idle=IDLE, absolute=ABSOLUTE) is None


def test_session_of_deactivated_user_is_refused(db: Session, now: datetime) -> None:
    user = make_user(db)
    token = accounts.start_session(db, user, now=now)
    user.is_active = False

    assert accounts.resolve_session(db, token, now=now, idle=IDLE, absolute=ABSOLUTE) is None


def test_end_session_revokes_it(db: Session, now: datetime) -> None:
    user = make_user(db)
    token = accounts.start_session(db, user, now=now)

    accounts.end_session(db, token, now=now)

    assert accounts.resolve_session(db, token, now=now, idle=IDLE, absolute=ABSOLUTE) is None


def test_end_session_with_unknown_token_is_harmless(db: Session, now: datetime) -> None:
    accounts.end_session(db, "made-up", now=now)
    accounts.end_session(db, None, now=now)
