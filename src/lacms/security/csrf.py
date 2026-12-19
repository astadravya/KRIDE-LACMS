"""Cross-site request forgery protection for HTML forms (v1.1 §10).

Pattern: *signed double-submit cookie*. Every page response carries a
``lacms_csrf`` cookie holding ``<random>.<hmac>``; every form repeats the same
value in a hidden ``csrf_token`` field. A forged cross-site form cannot read
the cookie, so it cannot supply a matching field. The HMAC stops an attacker
who can plant cookies (for example from a sibling subdomain) from choosing a
token of their own.

Every POST route must depend on :func:`require_csrf`; a test enforces this.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

from fastapi import Form, HTTPException, Request, status

COOKIE_NAME = "lacms_csrf"
FORM_FIELD = "csrf_token"


def _sign(secret: str, nonce: str) -> str:
    return hmac.new(secret.encode(), nonce.encode(), hashlib.sha256).hexdigest()


def new_token(secret: str) -> str:
    """Return a fresh signed token."""
    nonce = secrets.token_urlsafe(32)
    return f"{nonce}.{_sign(secret, nonce)}"


def _is_signed(secret: str, token: str) -> bool:
    nonce, _, signature = token.partition(".")
    return bool(nonce and signature) and hmac.compare_digest(signature, _sign(secret, nonce))


def tokens_match(secret: str, *, cookie_token: str | None, form_token: str | None) -> bool:
    """Return True only if both tokens are present, equal and correctly signed."""
    if not cookie_token or not form_token:
        return False
    return hmac.compare_digest(cookie_token, form_token) and _is_signed(secret, cookie_token)


def token_for(request: Request) -> str:
    """Return this request's token, reusing the cookie if it is valid.

    The middleware in ``lacms.web.middleware`` sets the cookie on the response.
    """
    secret: str = request.app.state.settings.secret_key
    cookie = request.cookies.get(COOKIE_NAME)
    token = cookie if cookie and _is_signed(secret, cookie) else new_token(secret)
    request.state.csrf_token = token
    return token


def require_csrf(request: Request, csrf_token: str | None = Form(None)) -> None:
    """FastAPI dependency: reject the request unless its CSRF token is valid."""
    secret: str = request.app.state.settings.secret_key
    if not tokens_match(
        secret, cookie_token=request.cookies.get(COOKIE_NAME), form_token=csrf_token
    ):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Form expired or invalid. Please retry.")
