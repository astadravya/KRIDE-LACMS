# 0008. Build a modular monolith on FastAPI, PostgreSQL and Jinja2

- **Status:** Accepted
- **Date:** 2026-12-19
- **Decided by:** Vasu D G (from v1.1 §9)

## Context

v1.1 §9 recommends a modular monolith and rules out microservices, a separate
workflow engine, Redis, React and a GIS platform in the first release. The
project must stay light but able to grow.

## Decision

| Layer | Choice |
|---|---|
| Web/API | Python 3.12+, FastAPI |
| UI | Server-rendered Jinja2 templates with Bootstrap 5 |
| Database | PostgreSQL |
| Data access / migrations | SQLAlchemy 2 + Alembic |
| Auth | Server-side sessions, Argon2 password hashing |
| Excel / PDF | OpenPyXL / ReportLab |
| Packaging | Docker ([0005](0005-docker-packaging.md)) |

Code lives in one package, `lacms`, split into one sub-package per business
module (v1.1 §3). Modules talk to each other through their service functions,
never through each other's tables.

## Consequences

- One deployable unit keeps operations simple for the demo and on-prem.
- Clear module boundaries keep a later split possible if scale demands it.

## Alternatives considered

- Microservices / SPA frontend: explicitly out of scope in v1.1 §9.
