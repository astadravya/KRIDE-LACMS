"""The business audit log is append-only (v1.1 §3.17, §10)."""

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from lacms.audit import service as audit
from lacms.audit.models import AuditLog
from tests.conftest import make_user


def test_record_stores_who_did_what_with_old_and_new_values(db: Session) -> None:
    user = make_user(db)

    event = audit.record(
        db,
        action="property.update",
        actor=user,
        entity_type="property",
        entity_id="P-001",
        old_values={"status": "draft"},
        new_values={"status": "submitted"},
        ip_address="203.0.113.5",
    )

    stored = db.get(AuditLog, event.id)
    assert stored is not None
    assert stored.actor_user_id == user.id
    assert stored.actor_username == user.username
    assert stored.old_values == {"status": "draft"}
    assert stored.new_values == {"status": "submitted"}
    assert stored.ip_address == "203.0.113.5"
    assert stored.occurred_at is not None


def test_record_without_actor_is_allowed_for_anonymous_events(db: Session) -> None:
    event = audit.record(db, action="login.failure", details={"username": "nobody"})

    assert event.actor_user_id is None
    assert event.details == {"username": "nobody"}


def test_orm_refuses_to_update_an_audit_event(db: Session) -> None:
    event = audit.record(db, action="test.event")
    event.action = "tampered"

    with pytest.raises(audit.AuditLogIsAppendOnlyError):
        db.flush()


def test_orm_refuses_to_delete_an_audit_event(db: Session) -> None:
    event = audit.record(db, action="test.event")
    db.delete(event)

    with pytest.raises(audit.AuditLogIsAppendOnlyError):
        db.flush()


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE audit_logs SET action = 'tampered'",
        "DELETE FROM audit_logs",
        "TRUNCATE audit_logs",
    ],
)
def test_database_refuses_to_change_audit_events(db: Session, statement: str) -> None:
    audit.record(db, action="test.event")
    db.flush()

    with pytest.raises(DBAPIError, match="append-only"), db.begin_nested():
        db.execute(text(statement))


def test_recent_lists_newest_first(db: Session) -> None:
    audit.record(db, action="first")
    audit.record(db, action="second")

    actions = [e.action for e in audit.recent(db, limit=2)]

    assert actions == ["second", "first"]
