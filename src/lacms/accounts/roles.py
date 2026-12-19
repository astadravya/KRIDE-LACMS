"""The roles LACMS knows about.

Taken from the dashboard audiences in v1.1 §8 plus a system administrator.
Finer per-action permissions, organisation scope and corridor/package scope
(v1.1 §3.1, §10) build on these in later steps.
"""

from enum import StrEnum


class RoleName(StrEnum):
    """Role codes stored in the ``roles`` table (seeded by migration 0001)."""

    ADMIN = "admin"  # manages users and settings
    MANAGEMENT = "management"  # MD / senior management dashboards
    LAND = "land"  # KRIDE Land Department
    FINANCE = "finance"  # KRIDE Finance
    KIADB = "kiadb"  # KIADB users; see only assigned records
    AUDITOR = "auditor"  # read-only access to full history


#: Human-readable labels, shown in the UI.
ROLE_LABELS: dict[RoleName, str] = {
    RoleName.ADMIN: "System administrator",
    RoleName.MANAGEMENT: "MD / senior management",
    RoleName.LAND: "Land Department",
    RoleName.FINANCE: "Finance",
    RoleName.KIADB: "KIADB",
    RoleName.AUDITOR: "Auditor",
}
