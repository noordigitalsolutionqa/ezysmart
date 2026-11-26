#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$HOME/ezy-smart-shop"

source venv/bin/activate

echo "EZY SMART SHOP MAINTENANCE"

python manage.py check

python manage.py audit_database

python manage.py security_audit

python manage.py purge_search_logs --days 30

python manage.py purge_traffic --days 180

python scripts/backup_project.py

echo "Maintenance completed."
