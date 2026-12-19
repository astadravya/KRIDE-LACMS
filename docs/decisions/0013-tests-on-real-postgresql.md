# 0013. Run the test suite against real PostgreSQL

- **Status:** Proposed (accepted when the owner merges the step 2 PR)
- **Date:** 2026-12-19
- **Decided by:** proposed in step 2

## Context

The audit log relies on PostgreSQL triggers, the schema uses JSONB, and the
schema is built only by Alembic ([0008](0008-modular-monolith-stack.md)).
SQLite would hide differences.

## Decision

- Tests run on PostgreSQL 18: a service container in CI, and
  `docker compose -f compose.dev.yaml up -d` locally.
- The test run migrates the database with Alembic (also testing the
  migrations), then wraps each test in a transaction that is rolled back.
- A test fails if the ORM models and the migrations disagree.
- CI also builds the Docker image and checks that the stack starts.

## Consequences

- Developers need Docker (or a local PostgreSQL) to run tests.

## Alternatives considered

- SQLite in memory: faster, but cannot test triggers or JSONB.
