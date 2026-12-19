#!/bin/sh
# Bring the database schema up to date, then start the web server.
# Alembic migrations are idempotent: an up-to-date database is left alone.
set -eu
lacms migrate
exec "$@"
