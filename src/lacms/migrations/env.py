"""Alembic environment: runs migrations against ``sqlalchemy.url``.

Use ``lacms.db.run_migrations`` from code, or from the repository root::

    alembic upgrade head
    alembic revision -m "add properties table"
"""

from alembic import context
from sqlalchemy import engine_from_config, pool

import lacms.accounts.models
import lacms.audit.models  # noqa: F401  (registers tables on Base.metadata)
from lacms.config import Settings
from lacms.db import Base

config = context.config
if not config.get_main_option("sqlalchemy.url"):
    config.set_main_option("sqlalchemy.url", Settings().database_url.replace("%", "%%"))

target_metadata = Base.metadata


def run_migrations_online() -> None:
    """Apply migrations using a live connection."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
