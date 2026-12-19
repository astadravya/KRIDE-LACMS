"""Argon2id password hashing (v1.1 §10).

Only hashes are stored. Parameters are argon2-cffi's defaults (RFC 9106 low
memory profile), which suit a small server. If they change, ``needs_rehash``
lets the login flow upgrade old hashes transparently.
"""

from __future__ import annotations

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

_hasher = PasswordHasher()

#: Hash of a random throwaway password, used to keep timing equal for unknown users.
_DUMMY_HASH = _hasher.hash("dummy-password-for-timing-equalisation")


def hash_password(password: str) -> str:
    """Return the Argon2id hash of ``password``."""
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Return True if ``password`` matches ``password_hash``."""
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def verify_against_dummy(password: str) -> bool:
    """Spend the same time as a real check, then return False.

    Called when the username does not exist, so response times do not reveal
    which usernames are valid.
    """
    verify_password(_DUMMY_HASH, password)
    return False


def needs_rehash(password_hash: str) -> bool:
    """Return True if the hash was made with older parameters."""
    return _hasher.check_needs_rehash(password_hash)
