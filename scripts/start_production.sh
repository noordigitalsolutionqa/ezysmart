#!/usr/bin/env bash

set -e

cd "$(dirname "$0")/.."

source venv/bin/activate

echo "Checking production configuration..."

python manage.py check --deploy --fail-level WARNING

python manage.py migrate --check

python manage.py launch_readiness --strict

if [ "${EZY_LAUNCH_APPROVED:-}" != "yes" ]; then

    echo "Manual launch approval is required."
    exit 1

fi

if ! command -v gunicorn >/dev/null 2>&1; then

    echo "Gunicorn is not installed."
    exit 1

fi

echo "Production startup checks passed."

exec gunicorn config.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 2 \
    --timeout 60

