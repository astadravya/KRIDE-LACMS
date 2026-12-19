"""Database engine, ORM base class, request-scoped sessions and migrations.

Schema changes are made only through Alembic migrations in
``lacms/migrations/versions`` (see docs/architecture/overview.md). The app never
calls ``create_all``.
"""

from __future__ import annotations

from collections.abc import Iterator
from functools import lru_cache
from importlib.resources import files
from typing import Literal

from alembic import command
from alembic.config import Config
from fastapi import Request
from sqlalchemy import Engine, MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

#: Predictable constraint names, so Alembic can find them again in later migrations.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Base class for every ORM model in every module."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


@lru_cache(maxsize=4)
def get_engine(database_url: str) -> Engine:
    """Return one shared connection pool per database URL."""
    return create_engine(database_url, pool_pre_ping=True)


def get_db(request: Request) -> Iterator[Session]:
    """FastAPI dependency: one session per request, closed afterwards.

    Route handlers commit explicitly once their work succeeds; anything not
    committed is rolled back when the session closes.
    """
    factory = sessionmaker(bind=get_engine(request.app.state.settings.database_url))
    with factory() as session:
        yield session


def alembic_config(database_url: str) -> Config:
    """Build an Alembic config pointing at the packaged migrations."""
    config = Config()
    config.set_main_option("script_location", str(files("lacms") / "migrations"))
    # ConfigParser treats % as interpolation; escape it for URL-encoded passwords.
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    return config


def run_migrations(
    database_url: str,
    revision: str = "head",
    *,
    direction: Literal["upgrade", "downgrade"] = "upgrade",
) -> None:
    """Upgrade (or downgrade) the database schema to ``revision``."""
    config = alembic_config(database_url)
    if direction == "upgrade":
        command.upgrade(config, revision)
    else:
        command.downgrade(config, revision)
