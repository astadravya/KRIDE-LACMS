# 0012. One append-only audit log, enforced by the database

- **Status:** Proposed (accepted when the owner merges the step 2 PR)
- **Date:** 2026-12-19
- **Decided by:** proposed in step 2, from v1.1 §3.17 and §10

## Context

v1.1 requires immutable audit events with old/new values, user and time.

## Decision

- One `audit_logs` table for all modules: action, actor (id and username
  copied at write time), entity type/id, old/new values and details as JSONB,
  IP address, timestamp.
- Events are written in the same transaction as the change they describe.
- Changes are blocked twice: an ORM guard, and PostgreSQL triggers that reject
  `UPDATE`, `DELETE` and `TRUNCATE` for every database user.
- Users are deactivated, never deleted, so every event keeps its actor.

## Consequences

- Correcting a mistake means a new event, never an edit.
- Purging old events (if KRIDE's retention policy ever requires it) needs a
  deliberate migration that drops the trigger.

## Alternatives considered

- Per-module history tables: harder for auditors to search in one place.
