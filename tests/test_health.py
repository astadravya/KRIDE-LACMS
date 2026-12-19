"""The /health endpoint is the first contract the app offers to Docker and CI."""

from fastapi.testclient import TestClient

from lacms import __version__
from lacms.main import app, create_app


def test_health_reports_ok_and_version() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": __version__}


def test_module_level_app_is_served_by_uvicorn() -> None:
    assert app.title == "KRIDE LACMS"
