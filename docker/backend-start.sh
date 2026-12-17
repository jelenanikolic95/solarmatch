#!/bin/sh
# Runs inside the backend container: migrate, add demo users (dev only), start the API.
set -e

alembic upgrade head

if [ "$DEBUG" = "true" ]; then
  python -m app.seed
fi

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
