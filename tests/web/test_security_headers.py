"""Every response carries browser security headers; every form post is CSRF-checked."""

from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from lacms.main import create_app
from lacms.security.csrf import require_csrf


def test_security_headers_on_pages(client: TestClient) -> None:
    response = client.get("/login")

    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["referrer-policy"] == "same-origin"
    assert "default-src 'self'" in response.headers["content-security-policy"]
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]


def test_pages_are_not_cached(client: TestClient) -> None:
    assert client.get("/login").headers["cache-control"] == "no-store"


def test_static_bootstrap_is_served_locally(client: TestClient) -> None:
    # Vendored so the on-prem server works without internet access.
    response = client.get("/static/vendor/bootstrap/bootstrap.min.css")

    assert response.status_code == 200
    assert "Bootstrap" in response.text[:300]


def test_every_state_changing_route_checks_csrf() -> None:
    app = create_app()
    unprotected = []
    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        if not (route.methods or set()) & {"POST", "PUT", "PATCH", "DELETE"}:
            continue
        calls = {dep.call for dep in route.dependant.dependencies}
        if require_csrf not in calls:
            unprotected.append(route.path)

    assert unprotected == []


def test_unknown_page_returns_404(client: TestClient) -> None:
    assert client.get("/no-such-page").status_code == 404
