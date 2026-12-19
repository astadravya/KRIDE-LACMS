"""Role checks guard pages; the audit trail is visible to admins and auditors (v1.1 §8)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from lacms.accounts.roles import RoleName
from tests.conftest import login, make_user


@pytest.mark.parametrize("role", [RoleName.ADMIN, RoleName.AUDITOR])
def test_audit_page_is_open_to_admins_and_auditors(
    client: TestClient, db: Session, role: RoleName
) -> None:
    make_user(db, username="reader", roles=(role,))
    login(client, "reader")

    response = client.get("/audit")

    assert response.status_code == 200
    assert "login.success" in response.text


def test_audit_page_is_forbidden_to_other_roles(client: TestClient, db: Session) -> None:
    make_user(db, username="officer", roles=(RoleName.LAND,))
    login(client, "officer")

    response = client.get("/audit")

    assert response.status_code == 403
    assert "permission" in response.text


def test_audit_page_requires_login(client: TestClient) -> None:
    assert client.get("/audit", follow_redirects=False).status_code == 303
