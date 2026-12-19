# Architecture overview

LACMS is a **modular monolith** ([decision 0008](../decisions/0008-modular-monolith-stack.md)):
one FastAPI application, one PostgreSQL database, server-rendered pages.

```
Browser ──HTTPS──> Nginx ──> FastAPI app (lacms) ──> PostgreSQL
                               │
                               ├─ accounts, masters, properties, parties, grouping
                               ├─ workflow, documents, valuation, awards, approvals
                               ├─ finance (demands, releases, disbursements)
                               ├─ entitlements, handover, reports, audit, imports
```

## Code layout

```
src/lacms/
  main.py            application factory and entry point
  <module>/          one sub-package per business module (v1.1 §3), added as built:
    models.py        SQLAlchemy tables owned by this module
    schemas.py       Pydantic input/output models
    service.py       business rules; the only API other modules may call
    routes.py        HTTP routes and page handlers
    (pages go in src/lacms/templates/<module>/)
tests/
  <module>/          tests mirror the source layout
  fixtures/synthetic/  generated demo data (the only data files allowed)
scripts/             repository maintenance tools
docs/                requirements, decisions, architecture, development guides
```

## Rules

- A module never imports another module's `models`; it calls its `service`.
- Business rules live in `service.py` and are unit-tested without HTTP.
- All configuration comes from environment variables.
- Schema changes only through Alembic migrations.

## What exists now (step 2)

| Package | Purpose |
|---|---|
| `config.py` | All settings from `LACMS_*` environment variables |
| `db.py` | ORM base, request-scoped sessions, `run_migrations` |
| `accounts/` | Users, roles, login, sessions, lockout; `deps.py` has `current_user` and `require_roles` for other modules |
| `audit/` | Append-only audit log (`service.record`) and the audit trail page |
| `security/` | Argon2id passwords, CSRF tokens |
| `web/` | Jinja2 rendering, security-header middleware, error pages, dashboard |
| `migrations/` | Alembic migrations (packaged with the app) |
| `templates/`, `static/` | Pages and vendored Bootstrap 5 |
| `cli.py` | `lacms migrate`, `lacms create-user` |

Protecting a new page:

```python
@router.get("/finance/releases")
def releases(request: Request, user: User = Depends(require_roles(RoleName.FINANCE))): ...

@router.post("/finance/releases", dependencies=[Depends(require_csrf)])  # every POST
def create_release(...): ...
```

Recording a change: `audit.record(db, action="release.approve", actor=user,
entity_type="release", entity_id=str(release.id), old_values=..., new_values=...)`
in the same transaction as the change.

## Deployment

```
Browser ─HTTPS─► Caddy (demo) or Nginx (on-prem) ─► app container :8000 ─► PostgreSQL container
```

See [docs/deployment/](../deployment/demo-akamai.md).
