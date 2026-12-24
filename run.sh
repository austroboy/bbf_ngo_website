#!/bin/bash
# Run BBF Connect on your Mac:   bash run.sh      → http://127.0.0.1:8000
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  echo "Creating Python environment (first time only)…"
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt
python manage.py migrate --noinput -v0
if [ ! -f data/.seeded_v4 ]; then
  echo "Loading BBF content and photos (first time only, about a minute)…"
  python manage.py seed_bbf || true
  python manage.py shell -c "
from django.contrib.auth import get_user_model
U = get_user_model()
if not U.objects.filter(username='admin').exists():
    U.objects.create_superuser('admin', 'admin@example.com', 'admin12345')
"
  touch data/.seeded_v4
  echo "Dashboard login →  admin / admin12345   (local only)"
fi
echo "Open http://127.0.0.1:8000   ·   Dashboard: http://127.0.0.1:8000/dashboard/"
python manage.py runserver
