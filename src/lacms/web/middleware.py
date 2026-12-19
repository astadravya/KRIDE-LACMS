"""HTTP middleware: security headers and the CSRF cookie (v1.1 §10)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response

from lacms.security import csrf

#: Only same-origin scripts, styles and images; Bootstrap is served locally.
CONTENT_SECURITY_POLICY = (
    "default-src 'self'; img-src 'self' data:; object-src 'none'; "
    "base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
)

SECURITY_HEADERS = {
    "Content-Security-Policy": CONTENT_SECURITY_POLICY,
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def install(app: FastAPI) -> None:
    """Attach the middleware to ``app``."""

    @app.middleware("http")
    async def security_middleware(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if not request.url.path.startswith("/static/"):
            # Pages can show personal data; keep them out of shared caches.
            response.headers.setdefault("Cache-Control", "no-store")
        token = getattr(request.state, "csrf_token", None)
        if token and request.cookies.get(csrf.COOKIE_NAME) != token:
            response.set_cookie(
                csrf.COOKIE_NAME,
                token,
                httponly=True,
                samesite="strict",
                secure=request.app.state.settings.cookie_secure,
            )
        return response
