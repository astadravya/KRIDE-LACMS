"""Account rules: creating users, checking passwords, and managing sessions.

Every function takes ``now`` so tests can control the clock. Callers commit.
"""

from __future__ import annotations

import hashlib
import secrets
from collections.abc import Iterable
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from lacms.accounts.models import Role, User, UserSession
from lacms.accounts.roles import RoleName
from lacms.audit import service as audit
from lacms.security import passwords

#: Failed attempts before the account is locked (v1.1 §10, login throttling).
MAX_FAILED_LOGINS = 5

#: How long a lock lasts.
LOCKOUT = timedelta(minutes=15)

#: Shortest password accepted. Longer passphrases are encouraged.
MIN_PASSWORD_LENGTH = 12


class UsernameTakenError(ValueError):
    """Another user already has this username."""


class WeakPasswordError(ValueError):
    """The password does not meet the minimum rules."""


def normalise_username(username: str) -> str:
    """Usernames are compared and stored lower-case, without surrounding spaces."""
    return username.strip().lower()


def find_user(db: Session, username: str) -> User | None:
    """Return the user with ``username`` (case-insensitive), or None."""
    return db.scalars(select(User).where(User.username == normalise_username(username))).first()


def create_user(
    db: Session,
    *,
    username: str,
    full_name: str,
    password: str,
    roles: Iterable[RoleName],
    organisation: str,
    created_by: User | None = None,
) -> User:
    """Create an active user with the given roles and record it in the audit log."""
    if len(password) < MIN_PASSWORD_LENGTH:
        raise WeakPasswordError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
    name = normalise_username(username)
    if find_user(db, name) is not None:
        raise UsernameTakenError(name)

    role_names = [role.value for role in roles]
    user = User(
        username=name,
        full_name=full_name,
        organisation=organisation,
        password_hash=passwords.hash_password(password),
        roles=list(db.scalars(select(Role).where(Role.name.in_(role_names)))),
    )
    db.add(user)
    db.flush()
    audit.record(
        db,
        action="user.create",
        actor=created_by,
        entity_type="user",
        entity_id=str(user.id),
        new_values={
            "username": name,
            "full_name": full_name,
            "organisation": organisation,
            "roles": sorted(role_names),
        },
    )
    return user


def authenticate(
    db: Session, username: str, password: str, *, now: datetime, ip_address: str | None = None
) -> User | None:
    """Return the user if the credentials are valid and the account may log in.

    Wrong passwords count towards a temporary lock. The reason for a refusal
    is written to the audit log but never shown to the person logging in.
    """
    user = find_user(db, username)
    if user is None:
        passwords.verify_against_dummy(password)
        return _refuse(db, None, username, "unknown_user", ip_address)
    if user.locked_until is not None and user.locked_until > now:
        return _refuse(db, user, username, "locked", ip_address)
    if not passwords.verify_password(user.password_hash, password):
        user.failed_login_count += 1
        if user.failed_login_count >= MAX_FAILED_LOGINS:
            user.locked_until = now + LOCKOUT
        return _refuse(db, user, username, "bad_password", ip_address)
    if not user.is_active:
        return _refuse(db, user, username, "inactive", ip_address)

    user.failed_login_count = 0
    user.locked_until = None
    user.last_login_at = now
    if passwords.needs_rehash(user.password_hash):  # pragma: no cover - only after param change
        user.password_hash = passwords.hash_password(password)
    audit.record(db, action="login.success", actor=user, ip_address=ip_address)
    return user


def _refuse(
    db: Session, user: User | None, username: str, reason: str, ip_address: str | None
) -> User | None:
    """Audit a refused login and return None for the caller to pass on."""
    audit.record(
        db,
        action="login.failure",
        actor=user,
        details={"username": normalise_username(username)[:64], "reason": reason},
        ip_address=ip_address,
    )
    return None


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def start_session(db: Session, user: User, *, now: datetime) -> str:
    """Create a session for ``user`` and return the secret token for the cookie."""
    token = secrets.token_urlsafe(32)
    db.add(
        UserSession(
            token_hash=_hash_token(token), user_id=user.id, created_at=now, last_seen_at=now
        )
    )
    db.flush()
    return token


def resolve_session(
    db: Session,
    token: str | None,
    *,
    now: datetime,
    idle: timedelta,
    absolute: timedelta,
) -> User | None:
    """Return the logged-in user for ``token``, or None if it is not valid now.

    A valid lookup counts as activity and pushes the idle timeout forward.
    """
    if not token:
        return None
    session = db.get(UserSession, _hash_token(token))
    if (
        session is None
        or session.ended_at is not None
        or not session.user.is_active
        or now - session.last_seen_at >= idle
        or now - session.created_at >= absolute
    ):
        return None
    session.last_seen_at = now
    return session.user


def end_session(db: Session, token: str | None, *, now: datetime) -> User | None:
    """End the session for ``token``. Returns its user, or None if there was none."""
    if not token:
        return None
    session = db.get(UserSession, _hash_token(token))
    if session is None or session.ended_at is not None:
        return None
    session.ended_at = now
    return session.user
