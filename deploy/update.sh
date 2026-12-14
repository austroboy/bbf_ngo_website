#!/bin/bash
# Pull the latest code from GitHub and restart. Content and uploads are kept.
set -e
cd /opt/bbfweb
sqlite3 db.sqlite3 ".backup backups/db-before-update-$(date +%F-%H%M).sqlite3"
git pull --ff-only
.venv/bin/pip install -q -r requirements.txt
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput -v0
sudo systemctl restart bbfweb
echo "Updated to: $(git log -1 --format='%h %s')"
