r"""Command-line administration.

Examples::

    lacms migrate                       # upgrade the database to the latest schema
    LACMS_NEW_USER_PASSWORD=... lacms create-user --username admin \\
        --full-name "Demo Admin" --role admin

The password is read from an environment variable, never a command-line
argument, so it does not appear in shell history or process listings.
"""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Sequence

from sqlalchemy.orm import Session, sessionmaker

from lacms.accounts import service as accounts
from lacms.accounts.roles import RoleName
from lacms.config import Settings
from lacms.db import get_engine, run_migrations

# Name of an environment variable, not a secret.
PASSWORD_ENV = "LACMS_NEW_USER_PASSWORD"  # noqa: S105  # nosec B105


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lacms", description="LACMS administration")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("migrate", help="upgrade the database schema to the latest version")
    create = sub.add_parser("create-user", help=f"create a user; password from ${PASSWORD_ENV}")
    create.add_argument("--username", required=True)
    create.add_argument("--full-name", required=True)
    create.add_argument("--organisation", default="KRIDE", choices=["KRIDE", "KIADB"])
    create.add_argument("--role", action="append", default=[], choices=[r.value for r in RoleName])
    return parser


def _create_user(db: Session, args: argparse.Namespace) -> int:
    password = os.environ.get(PASSWORD_ENV)
    if not password:
        print(f"Set {PASSWORD_ENV} to the new user's password.", file=sys.stderr)
        return 2
    if accounts.find_user(db, args.username) is not None:
        print(f"User {args.username} already exists; nothing changed.")
        return 0
    accounts.create_user(
        db,
        username=args.username,
        full_name=args.full_name,
        password=password,
        roles=[RoleName(r) for r in args.role],
        organisation=args.organisation,
    )
    db.commit()
    print(f"Created user {accounts.normalise_username(args.username)}.")
    return 0


def main(argv: Sequence[str] | None = None, *, session: Session | None = None) -> int:
    """Run a command and return its exit code. ``session`` is for tests."""
    args = _parser().parse_args(argv)
    settings = Settings()
    if args.command == "migrate":  # pragma: no cover - exercised by the Docker entrypoint
        run_migrations(settings.database_url)
        print("Database is up to date.")
        return 0
    if session is not None:
        return _create_user(session, args)
    with sessionmaker(bind=get_engine(settings.database_url))() as db:  # pragma: no cover
        return _create_user(db, args)


def run() -> None:  # pragma: no cover - thin wrapper for the console script
    """Console-script entry point."""
    raise SystemExit(main())
