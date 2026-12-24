#!/bin/bash
# ------------------------------------------------------------------
#  Update the live website after `git pull` (safe to run any time).
#  Usage on the server:   cd /opt/bbfweb && git pull && bash deploy/update.sh
#  - backs up the database first
#  - installs packages, migrates, collects static files
#  - first time on BBF Connect (v4): loads content, creates roles + admin user,
#    adds the new settings (Gemini, SSLCommerz, SMTP) to .env as empty placeholders
# ------------------------------------------------------------------
set -e
APP_DIR="${APP_DIR:-/opt/bbfweb}"
cd "$APP_DIR"
mkdir -p backups data media
STAMP="$(date +%F-%H%M)"

echo "==> 1/6 Backup"
[ -f data/bbf.sqlite3 ] && sqlite3 data/bbf.sqlite3 ".backup backups/bbf-before-update-$STAMP.sqlite3" || true
[ -f db.sqlite3 ] && [ ! -f backups/old-site-db.sqlite3 ] && cp db.sqlite3 backups/old-site-db.sqlite3 || true

echo "==> 2/6 Settings (.env)"
touch .env && chmod 600 .env
add() { grep -q "^$1=" .env || echo "$1=$2" >> .env; }
add DJANGO_DEBUG 0
grep -q "^DJANGO_SECRET_KEY=" .env || echo "DJANGO_SECRET_KEY=$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | head -c 50)" >> .env
grep -q "^BBF_ADMIN_PASSWORD=" .env || echo "BBF_ADMIN_PASSWORD=$(openssl rand -base64 18 | tr -dc 'A-Za-z0-9' | head -c 14)" >> .env
PUBLIC_IP="$(curl -s --max-time 5 http://checkip.amazonaws.com || hostname -I | awk '{print $1}')"
add DJANGO_ALLOWED_HOSTS "${PUBLIC_IP},localhost,127.0.0.1"
add DJANGO_CSRF_ORIGINS "http://${PUBLIC_IP}"
add SITE_URL ""
add GEMINI_API_KEY ""
add GEMINI_MODEL "gemini-2.5-flash"
add SSLCOMMERZ_STORE_ID ""
add SSLCOMMERZ_STORE_PASSWORD ""
add SSLCOMMERZ_SANDBOX 1
add EMAIL_HOST ""
add EMAIL_PORT 587
add EMAIL_HOST_USER ""
add EMAIL_HOST_PASSWORD ""
add EMAIL_USE_TLS 1
add DEFAULT_FROM_EMAIL '"Bright Bangladesh Forum <info@brightbangladeshforum.org>"'
set -a; . ./.env; set +a

echo "==> 3/6 Python packages"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

echo "==> 4/6 Database + static files"
.venv/bin/python manage.py migrate --noinput -v0
.venv/bin/python manage.py collectstatic --noinput -v0

if [ ! -f data/.seeded_v4 ]; then
  echo "==> 5/6 First run of BBF Connect: loading content + photos (a few minutes)"
  .venv/bin/python manage.py seed_bbf || echo "   (some images could not be downloaded — run: .venv/bin/python manage.py seed_bbf --images)"
  .venv/bin/python manage.py optimize_images || true
  .venv/bin/python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
U = get_user_model()
if not U.objects.filter(username='admin').exists():
    U.objects.create_superuser('admin', 'admin@brightbangladeshforum.org', os.environ['BBF_ADMIN_PASSWORD'])
    print('   admin user created')
"
  touch data/.seeded_v4
else
  echo "==> 5/6 Content already loaded — kept as it is"
  .venv/bin/python manage.py seed_bbf --roles -v0 || true
fi

# scheduled jobs: backups, scheduled news emails, monthly donor reminders
( crontab -l 2>/dev/null | grep -v '# bbfweb_' ;
  echo "45 2 * * * cd $APP_DIR && sqlite3 data/bbf.sqlite3 \".backup backups/bbf-\$(date +\%F).sqlite3\" && tar czf backups/media-\$(date +\%F).tgz media && find backups -name 'bbf-*' -mtime +30 -delete && find backups -name 'media-*' -mtime +30 -delete # bbfweb_backup";
  echo "*/15 * * * * cd $APP_DIR && .venv/bin/python manage.py send_scheduled_news >> data/cron.log 2>&1 # bbfweb_news";
  echo "0 10 1 * * cd $APP_DIR && .venv/bin/python manage.py send_monthly_reminders >> data/cron.log 2>&1 # bbfweb_monthly" ) | crontab -

echo "==> 6/6 Restart"
sudo systemctl restart bbfweb
sleep 2
CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1/ || true)
echo ""
echo "=================================================================="
echo " BBF Connect is live   (health check: HTTP $CODE)   $(git log -1 --format='%h %s' 2>/dev/null)"
echo " Website:    http://${PUBLIC_IP}/"
echo " Dashboard:  http://${PUBLIC_IP}/dashboard/   user: admin"
echo " Password:   $(grep '^BBF_ADMIN_PASSWORD=' .env | cut -d= -f2)"
echo " Keys (Gemini / SSLCommerz / SMTP):  nano $APP_DIR/.env   then: sudo systemctl restart bbfweb"
echo "=================================================================="
