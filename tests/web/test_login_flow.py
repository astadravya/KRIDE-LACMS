"""Login, logout and page protection through the browser-facing routes (v1.1 §3.1)."""

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from lacms.audit.models import AuditLog
from tests.conftest import TEST_PASSWORD, csrf_from, login, make_user


def test_home_redirects_anonymous_users_to_login(client: TestClient) -> None:
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/login"


def test_login_page_renders_a_form_with_a_csrf_token(client: TestClient) -> None:
    response = client.get("/login")

    assert response.status_code == 200
    assert 'name="csrf_token"' in response.text
    token = client.cookies.get("lacms_csrf")
    assert token
    assert token in response.text


def test_login_without_csrf_token_is_forbidden(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    client.get("/login")

    response = client.post("/login", data={"username": "officer", "password": TEST_PASSWORD})

    assert response.status_code == 403


def test_login_with_wrong_password_shows_a_generic_error(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    token = csrf_from(client)

    response = client.post(
        "/login", data={"username": "officer", "password": "wrong", "csrf_token": token}
    )

    assert response.status_code == 401
    assert "Invalid username or password" in response.text
    assert client.cookies.get("lacms_session") is None


def test_successful_login_sets_a_hardened_session_cookie(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    token = csrf_from(client)

    response = client.post(
        "/login",
        data={"username": "officer", "password": TEST_PASSWORD, "csrf_token": token},
        follow_redirects=False,
    )

    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard"
    cookie = next(
        h for h in response.headers.get_list("set-cookie") if h.startswith("lacms_session=")
    )
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/" in cookie


def test_dashboard_requires_login(client: TestClient) -> None:
    response = client.get("/dashboard", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/login"


def test_dashboard_greets_the_logged_in_user(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    login(client, "officer")

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert "Synthetic Officer" in response.text
    assert "land" in response.text


def test_home_sends_logged_in_users_to_dashboard(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    login(client, "officer")

    response = client.get("/", follow_redirects=False)

    assert response.headers["location"] == "/dashboard"


def test_logout_ends_the_session(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    login(client, "officer")
    token = csrf_from(client, "/dashboard")

    response = client.post("/logout", data={"csrf_token": token}, follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/login"
    events = list(db.scalars(select(AuditLog.action).where(AuditLog.action == "logout")))
    assert events == ["logout"]
    assert client.get("/dashboard", follow_redirects=False).status_code == 303


def test_logout_without_csrf_token_is_forbidden(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    login(client, "officer")

    assert client.post("/logout").status_code == 403


def test_forged_session_cookie_is_ignored(client: TestClient) -> None:
    client.cookies.set("lacms_session", "forged")

    response = client.get("/dashboard", follow_redirects=False)

    assert response.status_code == 303


def test_login_page_sends_logged_in_users_to_dashboard(client: TestClient, db: Session) -> None:
    make_user(db, username="officer")
    login(client, "officer")

    response = client.get("/login", follow_redirects=False)

    assert response.headers["location"] == "/dashboard"


def test_logout_without_a_session_still_returns_to_login(client: TestClient) -> None:
    token = csrf_from(client)

    response = client.post("/logout", data={"csrf_token": token}, follow_redirects=False)

    assert response.headers["location"] == "/login"


def test_csrf_cookie_is_reused_while_valid(client: TestClient) -> None:
    first = csrf_from(client)

    assert csrf_from(client) == first
