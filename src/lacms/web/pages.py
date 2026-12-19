"""General pages that belong to no single business module."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse

from lacms.accounts.deps import current_user, optional_user
from lacms.accounts.models import User
from lacms.web.templating import render

router = APIRouter(tags=["pages"])


@router.get("/")
def home(user: User | None = Depends(optional_user)) -> RedirectResponse:  # noqa: B008
    """Send people to the dashboard, or to log in first."""
    target = "/dashboard" if user is not None else "/login"
    return RedirectResponse(target, status.HTTP_303_SEE_OTHER)


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, _user: User = Depends(current_user)) -> HTMLResponse:  # noqa: B008
    """Landing page after login. Role dashboards (v1.1 §8) are added per module."""
    return render(request, "dashboard.html")
