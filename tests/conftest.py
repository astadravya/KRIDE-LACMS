"""Shared test fixtures.

Tests run against a real PostgreSQL database because the audit log relies on
PostgreSQL triggers and the production schema is built by Alembic. The
database is migrated once per test run; every test then runs inside a
transaction that is rolled back, so tests never see each other's data.

Point ``LACMS_TEST_DATABASE_URL`` at an empty database you can throw away.
CI starts one as a service container; locally ``docker compose up -d db``
gives you one (see README).
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Connection, Engine, create_engine
from sqlalchemy.orm import Session

from lacms.accounts import service as accounts
from lacms.accounts.models import User
from lacms.accounts.roles import RoleName
from lacms.config import Settings
from lacms.db import get_db, run_migrations
from lacms.main import create_app

TEST_DATABASE_URL = os.environ.get(
    "LACMS_TEST_DATABASE_URL",
    "postgresql+psycopg://lacms:lacms@localhost:5432/lacms_test",
)

#: Password used by every test user. Synthetic; never a real credential.
TEST_PASSWORD = "Synthetic-Test-Pass-2026"


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Settings for tests: real database, fixed secret, development mode."""
    return Settings(
        env="test",
        database_url=TEST_DATABASE_URL,
        secret_key="test-secret-key-that-is-long-enough-for-hmac",
    )


@pytest.fixture(scope="session")
def engine(settings: Settings) -> Iterator[Engine]:
    """Migrate the test database to the latest schema once per run."""
    run_migrations(settings.database_url, "base", direction="downgrade")
    run_migrations(settings.database_url, "head")
    eng = create_engine(settings.database_url)
    yield eng
    eng.dispose()


@pytest.fixture
def connection(engine: Engine) -> Iterator[Connection]:
    """A connection whose outer transaction is rolled back after the test."""
    with engine.connect() as conn:
        outer = conn.begin()
        yield conn
        if outer.is_active:
            outer.rollback()


@pytest.fixture
def db(connection: Connection) -> Iterator[Session]:
    """ORM session bound to the rolled-back test transaction.

    ``create_savepoint`` lets code under test call ``commit()`` freely: each
    commit only releases a savepoint, and the outer rollback still discards it.
    """
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    yield session
    session.close()


@pytest.fixture
def client(settings: Settings, db: Session) -> Iterator[TestClient]:
    """HTTP client for the app, sharing the test's database session."""
    app = create_app(settings)

    def _db() -> Iterator[Session]:
        yield db

    app.dependency_overrides[get_db] = _db
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client


@pytest.fixture
def now() -> datetime:
    """A fixed 'current time' so expiry and lockout tests are deterministic."""
    return datetime(2026, 12, 19, 10, 0, tzinfo=UTC)


def make_user(
    db: Session,
    username: str = "officer",
    roles: tuple[RoleName, ...] = (RoleName.LAND,),
    *,
    is_active: bool = True,
) -> User:
    """Create a synthetic user with ``TEST_PASSWORD``."""
    user = accounts.create_user(
        db,
        username=username,
        full_name=f"Synthetic {username.title()}",
        password=TEST_PASSWORD,
        roles=roles,
        organisation="KRIDE",
    )
    user.is_active = is_active
    db.flush()
    return user


def csrf_from(client: TestClient, path: str = "/login") -> str:
    """GET a page and return the CSRF token the server issued for forms."""
    response = client.get(path)
    token = client.cookies.get("lacms_csrf")
    assert token, f"no CSRF cookie issued by GET {path} (status {response.status_code})"
    return token


def login(client: TestClient, username: str, password: str = TEST_PASSWORD) -> None:
    """Log ``username`` in through the real login form."""
    token = csrf_from(client)
    response = client.post(
        "/login",
        data={"username": username, "password": password, "csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 303, response.text
