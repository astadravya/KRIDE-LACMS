"""The single Jinja2 environment used by every module's pages."""

from __future__ import annotations

from importlib.resources import files
from typing import Any

from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from lacms import __version__
from lacms.accounts.roles import ROLE_LABELS
from lacms.security import csrf

#: Autoescaping is on for .html files, so user data cannot inject markup.
templates = Jinja2Templates(directory=str(files("lacms") / "templates"))
templates.env.globals["app_version"] = __version__
templates.env.globals["role_labels"] = ROLE_LABELS


def render(
    request: Request, name: str, context: dict[str, Any] | None = None, status_code: int = 200
) -> HTMLResponse:
    """Render ``name`` with the current user and a CSRF token always available."""
    base = {
        "user": getattr(request.state, "user", None),
        "csrf_token": csrf.token_for(request),
    }
    return templates.TemplateResponse(
        request, name, {**base, **(context or {})}, status_code=status_code
    )
