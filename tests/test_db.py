"""The real request-scoped database dependency works end to end."""

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from lacms.config import Settings
from lacms.db import get_engine
from lacms.main import create_app


def test_app_uses_its_own_database_session_without_overrides(
    engine: Engine, settings: Settings
) -> None:
    with TestClient(create_app(settings)) as client:
        response = client.get("/dashboard", follow_redirects=False)

    assert response.status_code == 303


def test_engine_is_shared_per_url(settings: Settings) -> None:
    assert get_engine(settings.database_url) is get_engine(settings.database_url)
