#!/bin/sh
# Runs once, when the database volume is first created: adds the database the tests use.
set -e
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  -c "CREATE DATABASE solarmatch_test OWNER \"$POSTGRES_USER\";"
