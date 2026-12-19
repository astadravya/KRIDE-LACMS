"""Alembic migrations must apply cleanly in both directions."""

from sqlalchemy import Engine, inspect

from lacms.config import Settings
from lacms.db import run_migrations

EXPECTED_TABLES = {"users", "roles", "user_roles", "user_sessions", "audit_logs"}


def test_upgrade_creates_the_foundation_tables(engine: Engine) -> None:
    assert set(inspect(engine).get_table_names()) >= EXPECTED_TABLES


def test_downgrade_then_upgrade_round_trips(engine: Engine, settings: Settings) -> None:
    run_migrations(settings.database_url, "base", direction="downgrade")
    assert not EXPECTED_TABLES & set(inspect(engine).get_table_names())

    run_migrations(settings.database_url, "head")
    assert set(inspect(engine).get_table_names()) >= EXPECTED_TABLES


def test_models_match_the_migrated_schema(engine: Engine) -> None:
    # If this fails, a model changed without a migration: run
    # `alembic revision --autogenerate -m "..."` and review the result.
    from alembic.autogenerate import compare_metadata
    from alembic.runtime.migration import MigrationContext

    from lacms.db import Base

    with engine.connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)

    assert diff == []
