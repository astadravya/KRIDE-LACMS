"""Write and read the audit log."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any

from sqlalchemy import event, select
from sqlalchemy.orm import Session, UOWTransaction

from lacms.audit.models import AuditLog

if TYPE_CHECKING:
    from lacms.accounts.models import User


class AuditLogIsAppendOnlyError(RuntimeError):
    """Raised when code tries to change or delete an audit event."""


def record(
    db: Session,
    *,
    action: str,
    actor: User | None = None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    old_values: dict[str, Any] | None = None,
    new_values: dict[str, Any] | None = None,
    details: dict[str, Any] | None = None,
    ip_address: str | None = None,
) -> AuditLog:
    """Add an audit event to the session and flush it.

    The event commits or rolls back together with the business change it
    describes, so the log never claims something that did not happen.
    """
    entry = AuditLog(
        action=action,
        actor_user_id=actor.id if actor else None,
        actor_username=actor.username if actor else None,
        entity_type=entity_type,
        entity_id=entity_id,
        old_values=old_values,
        new_values=new_values,
        details=details,
        ip_address=ip_address,
    )
    db.add(entry)
    db.flush()
    return entry


def recent(db: Session, *, limit: int = 100) -> Sequence[AuditLog]:
    """Return the newest ``limit`` events, newest first."""
    return db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)).all()


@event.listens_for(Session, "before_flush")
def _refuse_changes(session: Session, _ctx: UOWTransaction, _instances: object) -> None:
    """ORM guard: block updates and deletes of audit events before they reach SQL."""
    for obj in (*session.dirty, *session.deleted):
        if isinstance(obj, AuditLog) and (obj in session.deleted or session.is_modified(obj)):
            raise AuditLogIsAppendOnlyError("audit_logs is append-only")
