"""Audit trail page for administrators and auditors (v1.1 §8)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from lacms.accounts.deps import require_roles
from lacms.accounts.models import User
from lacms.accounts.roles import RoleName
from lacms.audit import service
from lacms.db import get_db
from lacms.web.templating import render

router = APIRouter(tags=["audit"])


@router.get("/audit", response_class=HTMLResponse)
def audit_list(
    request: Request,
    _user: User = Depends(require_roles(RoleName.ADMIN, RoleName.AUDITOR)),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
) -> HTMLResponse:
    """Show the most recent audit events."""
    return render(request, "audit/list.html", {"events": service.recent(db, limit=200)})
