"""Application entry point.

Run locally with::

    uvicorn lacms.main:app --reload
"""

from fastapi import FastAPI

from lacms import __version__


def create_app() -> FastAPI:
    """Build and return the FastAPI application.

    An application factory keeps tests isolated: each test can build a fresh
    app with its own configuration instead of sharing one global instance.
    """
    application = FastAPI(title="KRIDE LACMS", version=__version__)

    @application.get("/health", tags=["ops"])
    def health() -> dict[str, str]:
        """Report that the service is running. Used by Docker and load balancers."""
        return {"status": "ok", "version": __version__}

    return application


app = create_app()
