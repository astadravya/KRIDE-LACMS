"""Application entry point.

Run locally with::

    uvicorn lacms.main:app --reload

In Docker, uvicorn runs ``lacms.main:app`` with several worker processes.
"""

from importlib.resources import files

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from lacms import __version__
from lacms.accounts.routes import router as accounts_router
from lacms.audit.routes import router as audit_router
from lacms.config import Settings
from lacms.web import errors, middleware
from lacms.web.pages import router as pages_router


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build and return the FastAPI application.

    An application factory keeps tests isolated: each test can build a fresh
    app with its own configuration instead of sharing one global instance.
    """
    settings = settings or Settings()
    is_dev = settings.env != "production"
    application = FastAPI(
        title="KRIDE LACMS",
        version=__version__,
        # API docs only outside production; they reveal the route map.
        docs_url="/docs" if is_dev else None,
        redoc_url=None,
        openapi_url="/openapi.json" if is_dev else None,
    )
    application.state.settings = settings

    @application.get("/health", tags=["ops"])
    def health() -> dict[str, str]:
        """Report that the service is running. Used by Docker and load balancers."""
        return {"status": "ok", "version": __version__}

    application.mount(
        "/static", StaticFiles(directory=str(files("lacms") / "static")), name="static"
    )
    application.include_router(pages_router)
    application.include_router(accounts_router)
    application.include_router(audit_router)
    middleware.install(application)
    errors.install(application)
    return application


app = create_app()
