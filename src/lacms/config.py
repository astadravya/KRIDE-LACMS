"""Application settings, read only from environment variables.

Every value can be set with an ``LACMS_``-prefixed environment variable, for
example ``LACMS_DATABASE_URL``. The same Docker image therefore runs in CI, on
the cloud demo and on-prem; only the environment differs (decision 0005).

Development defaults let a new developer start the app with no setup. In
``production`` the settings refuse to start with a missing or weak secret key,
and cookies are always marked ``Secure`` (HTTPS only).
"""

from __future__ import annotations

from typing import Literal, Self

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

#: Placeholder secret for local development only. Production refuses it.
DEV_SECRET_KEY = "change-me"  # noqa: S105  # nosec B105

#: Shortest secret key production will accept (characters).
MIN_SECRET_KEY_LENGTH = 32


class Settings(BaseSettings):
    """All runtime configuration for LACMS."""

    model_config = SettingsConfigDict(env_prefix="LACMS_", env_file=".env", extra="ignore")

    #: ``development`` and ``test`` relax HTTPS-only cookies; ``production`` does not.
    env: Literal["development", "test", "production"] = "development"

    #: SQLAlchemy URL, e.g. ``postgresql+psycopg://user:pass@host:5432/lacms``.
    database_url: str = "postgresql+psycopg://lacms:lacms@localhost:5432/lacms"

    #: Signs CSRF tokens. Generate one with
    #: ``python -c "import secrets; print(secrets.token_urlsafe(48))"``.
    secret_key: str = DEV_SECRET_KEY

    #: A session ends after this many minutes without a request.
    session_idle_minutes: int = 30

    #: A session ends this many hours after login, however active it is.
    session_absolute_hours: int = 8

    #: Mark cookies ``Secure``. Forced on in production.
    cookie_secure: bool = False

    @model_validator(mode="after")
    def _enforce_production_safety(self) -> Self:
        """Refuse unsafe values when running in production."""
        if self.env == "production":
            if self.secret_key == DEV_SECRET_KEY or len(self.secret_key) < MIN_SECRET_KEY_LENGTH:
                msg = (
                    f"secret_key must be set to a random value of at least "
                    f"{MIN_SECRET_KEY_LENGTH} characters in production"
                )
                raise ValueError(msg)
            self.cookie_secure = True
        return self
