"""Settings come only from the environment and refuse unsafe production values."""

import pytest
from pydantic import ValidationError

from lacms.config import Settings


def test_reads_values_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LACMS_DATABASE_URL", "postgresql+psycopg://u:p@db:5432/x")
    monkeypatch.setenv("LACMS_SESSION_IDLE_MINUTES", "15")

    settings = Settings()

    assert settings.database_url == "postgresql+psycopg://u:p@db:5432/x"
    assert settings.session_idle_minutes == 15


def test_development_defaults_are_usable_without_configuration() -> None:
    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.env == "development"
    assert settings.cookie_secure is False


def test_production_requires_a_real_secret_key() -> None:
    with pytest.raises(ValidationError, match="secret_key"):
        Settings(env="production", secret_key="change-me")


def test_production_rejects_a_short_secret_key() -> None:
    with pytest.raises(ValidationError, match="secret_key"):
        Settings(env="production", secret_key="short")


def test_production_forces_secure_cookies() -> None:
    settings = Settings(env="production", secret_key="x" * 40)

    assert settings.cookie_secure is True
