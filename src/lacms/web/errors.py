"""Turn access errors into friendly pages instead of JSON."""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import HTTPException
from fastapi.responses import RedirectResponse, Response

from lacms.accounts.deps import LoginRequiredError, PermissionDeniedError
from lacms.web.templating import render


def install(app: FastAPI) -> None:
    """Register the error handlers on ``app``."""

    @app.exception_handler(LoginRequiredError)
    async def _login_required(_request: Request, _exc: LoginRequiredError) -> Response:
        return RedirectResponse("/login", status.HTTP_303_SEE_OTHER)

    @app.exception_handler(PermissionDeniedError)
    async def _forbidden(request: Request, _exc: PermissionDeniedError) -> Response:
        return render(
            request,
            "error.html",
            {"title": "Not allowed", "message": "You do not have permission to view this page."},
            status_code=status.HTTP_403_FORBIDDEN,
        )

    @app.exception_handler(HTTPException)
    async def _http_error(request: Request, exc: HTTPException) -> Response:
        return render(
            request,
            "error.html",
            {"title": f"Error {exc.status_code}", "message": str(exc.detail)},
            status_code=exc.status_code,
        )
