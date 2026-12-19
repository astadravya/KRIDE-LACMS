"""FastAPI dependencies that other modules use to protect their routes.

Example::

    @router.get("/finance/releases")
    def releases(user: User = Depends(require_roles(RoleName.FINANCE))) -> ...
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from lacms.accounts import service
from lacms.accounts.models import User
from lacms.accounts.roles import RoleName
from lacms.db import get_db

SESSION_COOKIE = "lacms_session"


class LoginRequiredError(Exception):
    """No valid session. The app turns this into a redirect to the login page."""


class PermissionDeniedError(Exception):
    """Logged in, but without a role this page needs. Rendered as a 403 page."""


def utcnow() -> datetime:
    """Return the current time in UTC."""
    return datetime.now(UTC)


def optional_user(request: Request, db: Session = Depends(get_db)) -> User | None:  # noqa: B008
    """Return the logged-in user, or None. Commits the session's activity time."""
    settings = request.app.state.settings
    user = service.resolve_session(
        db,
        request.cookies.get(SESSION_COOKIE),
        now=utcnow(),
        idle=timedelta(minutes=settings.session_idle_minutes),
        absolute=timedelta(hours=settings.session_absolute_hours),
    )
    if user is not None:
        db.commit()
    request.state.user = user
    return user


def current_user(user: User | None = Depends(optional_user)) -> User:  # noqa: B008
    """Return the logged-in user or send the browser to the login page."""
    if user is None:
        raise LoginRequiredError
    return user


def require_roles(*roles: RoleName) -> Callable[[User], User]:
    """Build a dependency that allows only users holding one of ``roles``."""

    def _check(user: User = Depends(current_user)) -> User:  # noqa: B008
        if not user.has_any_role(*roles):
            raise PermissionDeniedError
        return user

    return _check
