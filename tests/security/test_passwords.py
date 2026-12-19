"""Passwords are stored only as Argon2id hashes (v1.1 §10)."""

from lacms.security import passwords


def test_hash_is_argon2id_and_never_the_plain_password() -> None:
    hashed = passwords.hash_password("Synthetic-Pass-1")

    assert hashed.startswith("$argon2id$")
    assert "Synthetic-Pass-1" not in hashed


def test_verify_accepts_the_right_password_only() -> None:
    hashed = passwords.hash_password("Synthetic-Pass-1")

    assert passwords.verify_password(hashed, "Synthetic-Pass-1")
    assert not passwords.verify_password(hashed, "wrong")


def test_verify_rejects_a_malformed_hash() -> None:
    assert not passwords.verify_password("not-a-hash", "anything")


def test_dummy_verify_takes_the_same_path_for_unknown_users() -> None:
    # Returns False, but still spends the hashing time so attackers cannot
    # tell unknown usernames from wrong passwords by timing.
    assert passwords.verify_against_dummy("anything") is False


def test_needs_rehash_is_false_for_current_parameters() -> None:
    assert not passwords.needs_rehash(passwords.hash_password("x"))
