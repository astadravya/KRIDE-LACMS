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
    templates/       Jinja2 templates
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

Status: only `main.py` and the `/health` endpoint exist (step 1 baseline).
