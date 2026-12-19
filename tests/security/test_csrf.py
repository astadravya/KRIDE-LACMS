"""CSRF tokens are signed and compared in constant time (v1.1 §10)."""

from lacms.security import csrf

SECRET = "test-secret-key-that-is-long-enough-for-hmac"


def test_new_token_validates_against_itself() -> None:
    token = csrf.new_token(SECRET)

    assert csrf.tokens_match(SECRET, cookie_token=token, form_token=token)


def test_tokens_differ_each_time() -> None:
    assert csrf.new_token(SECRET) != csrf.new_token(SECRET)


def test_mismatched_tokens_are_rejected() -> None:
    a, b = csrf.new_token(SECRET), csrf.new_token(SECRET)

    assert not csrf.tokens_match(SECRET, cookie_token=a, form_token=b)


def test_missing_tokens_are_rejected() -> None:
    token = csrf.new_token(SECRET)

    assert not csrf.tokens_match(SECRET, cookie_token=None, form_token=token)
    assert not csrf.tokens_match(SECRET, cookie_token=token, form_token=None)


def test_token_signed_with_another_secret_is_rejected() -> None:
    forged = csrf.new_token("some-other-secret-that-is-long-enough")

    assert not csrf.tokens_match(SECRET, cookie_token=forged, form_token=forged)


def test_malformed_token_is_rejected() -> None:
    assert not csrf.tokens_match(SECRET, cookie_token="abc", form_token="abc")
