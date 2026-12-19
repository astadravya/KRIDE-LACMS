"""Login and logout pages."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from lacms.accounts import service
from lacms.accounts.deps import SESSION_COOKIE, optional_user, utcnow
from lacms.accounts.models import User
from lacms.audit import service as audit
from lacms.db import get_db
from lacms.security.csrf import require_csrf
from lacms.web.templating import render

router = APIRouter(tags=["accounts"])


def client_ip(request: Request) -> str | None:
    """Return the caller's IP address (the real client, via the proxy headers)."""
    return request.client.host if request.client else None


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, user: User | None = Depends(optional_user)) -> Response:  # noqa: B008
    """Show the login form, or skip it if already logged in."""
    if user is not None:
        return RedirectResponse("/dashboard", status.HTTP_303_SEE_OTHER)
    return render(request, "accounts/login.html")


@router.post("/login", dependencies=[Depends(require_csrf)])
def login_submit(
    request: Request,
    username: str = Form(..., max_length=64),
    password: str = Form(..., max_length=256),
    db: Session = Depends(get_db),  # noqa: B008
) -> Response:
    """Check credentials; on success start a session and go to the dashboard."""
    user = service.authenticate(db, username, password, now=utcnow(), ip_address=client_ip(request))
    if user is None:
        db.commit()  # keep the failure count and audit event
        return render(
            request,
            "accounts/login.html",
            {"error": "Invalid username or password.", "username": username},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    token = service.start_session(db, user, now=utcnow())
    db.commit()
    response = RedirectResponse("/dashboard", status.HTTP_303_SEE_OTHER)
    settings = request.app.state.settings
    response.set_cookie(
        SESSION_COOKIE,
        token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=settings.session_absolute_hours * 3600,
    )
    return response


@router.post("/logout", dependencies=[Depends(require_csrf)])
def logout(request: Request, db: Session = Depends(get_db)) -> Response:  # noqa: B008
    """End the session and return to the login page."""
    user = service.end_session(db, request.cookies.get(SESSION_COOKIE), now=utcnow())
    if user is not None:
        audit.record(db, action="logout", actor=user, ip_address=client_ip(request))
    db.commit()
    response = RedirectResponse("/login", status.HTTP_303_SEE_OTHER)
    response.delete_cookie(SESSION_COOKIE)
    return response
