#!/bin/bash
# Bright Bangladesh Forum website — one-command setup and run (macOS / Linux)
set -e
cd "$(dirname "$0")"
PORT="${PORT:-8000}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is not installed. Install it from https://www.python.org/downloads/ and run this again."
  exit 1
fi

if [ ! -d ".venv" ]; then
  echo "→ Creating virtual environment…"
  python3 -m venv .venv
fi
source .venv/bin/activate

echo "→ Installing packages…"
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt --quiet

echo "→ Preparing database…"
python manage.py migrate --noinput

echo "→ Loading content (English + বাংলা) and images…"
python manage.py seed_bbf
python manage.py optimize_images

python manage.py shell -c "
from django.contrib.auth import get_user_model
U = get_user_model()
if not U.objects.filter(username='admin').exists():
    U.objects.create_superuser('admin', 'admin@brightbangladeshforum.org', 'bbf12345')
    print('→ Dashboard account created: admin / bbf12345')
"

echo ""
echo "============================================================"
echo "  Website   : http://127.0.0.1:${PORT}/"
echo "  Dashboard : http://127.0.0.1:${PORT}/dashboard/"
echo "  Login     : admin / bbf12345   (change it after first login)"
echo "  Stop      : press Control + C"
echo "============================================================"
echo ""
( sleep 2; command -v open >/dev/null && open "http://127.0.0.1:${PORT}/" ) &
python manage.py runserver "127.0.0.1:${PORT}"
