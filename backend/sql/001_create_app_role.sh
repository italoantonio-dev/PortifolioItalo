#!/bin/sh
set -eu

# Runs only on the first initialization of the PostgreSQL data volume.
psql --set ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<SQL
CREATE ROLE "$APP_DB_USER" LOGIN PASSWORD '$APP_DB_PASSWORD';
GRANT CONNECT ON DATABASE "$POSTGRES_DB" TO "$APP_DB_USER";
SQL
