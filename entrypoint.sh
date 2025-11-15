#!/usr/bin/env bash
set -e

echo "Waiting for PostgreSQL..."
while ! bash -c 'echo > /dev/tcp/db/5432' 2>/dev/null; do
  sleep 1
done

echo "Postgres is up!"

# Start app
exec "$@"
