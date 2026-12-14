#!/bin/bash
# ------------------------------------------------------------------
#  One-time server setup for the Bright Bangladesh Forum website
#  (Ubuntu 22.04 / 24.04).  Usage:  bash setup_server.sh
#  Optional env:  REPO=<git url>  DOMAIN=brightbangladeshforum.org  EMAIL=you@x.org
# ------------------------------------------------------------------
set -e
REPO="${REPO:-https://github.com/austroboy/bbf_ngo_website.git}"
APP_DIR=/opt/bbfweb
RUN_USER="$(whoami)"

echo "==> 1/7 Installing system packages"
sudo apt-get update -y -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q python3 python3-venv python3-pip git nginx sqlite3 curl \
  libjpeg-dev zlib1g-dev

echo "==> 2/7 Getting the code"
sudo mkdir -p "$APP_DIR" && sudo chown "$RUN_USER:$RUN_USER" "$APP_DIR"
if [ -d "$APP_DIR/.git" ]; then git -C "$APP_DIR" pull --ff-only; else git clone "$REPO" "$APP_DIR"; fi
cd "$APP_DIR"

echo "==> 3/7 Python environment"
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

echo "==> 4/7 Configuration"
PUBLIC_IP="$(curl -s --max-time 5 http://checkip.amazonaws.com || hostname -I | awk '{print $1}')"
if [ ! -f .env ]; then
  SECRET="$(openssl rand -base64 48 | tr -dc 'A-Za-z0-9' | head -c 50)"
  ADMIN_PASS="$(openssl rand -base64 18 | tr -dc 'A-Za-z0-9' | head -c 14)"
  cat > .env <<ENV
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=${SECRET}
DJANGO_ALLOWED_HOSTS=${PUBLIC_IP},localhost,127.0.0.1${DOMAIN:+,$DOMAIN,www.$DOMAIN}
DJANGO_CSRF_ORIGINS=http://${PUBLIC_IP}${DOMAIN:+,http://$DOMAIN,https://$DOMAIN,https://www.$DOMAIN}
BBF_ADMIN_PASSWORD=${ADMIN_PASS}
ENV
  chmod 600 .env
fi
set -a; . ./.env; set +a

echo "==> 5/7 Database, content & images (downloads photos from the old site — takes a few minutes)"
.venv/bin/python manage.py migrate --noinput -v0
.venv/bin/python manage.py collectstatic --noinput -v0
mkdir -p media backups
if [ ! -f .seeded ]; then
  .venv/bin/python manage.py seed_bbf || echo "   (some images could not be downloaded — run seed_bbf --images later)"
  .venv/bin/python manage.py optimize_images || true
  .venv/bin/python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
U = get_user_model()
if not U.objects.filter(username='admin').exists():
    U.objects.create_superuser('admin', 'admin@brightbangladeshforum.org', os.environ['BBF_ADMIN_PASSWORD'])
"
  touch .seeded
fi

echo "==> 6/7 App service (gunicorn) + web server (nginx)"
sudo tee /etc/systemd/system/bbfweb.service >/dev/null <<UNIT
[Unit]
Description=Bright Bangladesh Forum website
After=network.target

[Service]
User=${RUN_USER}
WorkingDirectory=${APP_DIR}
ExecStart=${APP_DIR}/.venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8003 --workers 3 --timeout 120
Restart=always

[Install]
WantedBy=multi-user.target
UNIT
sudo tee /etc/nginx/sites-available/bbfweb >/dev/null <<NGINX
server {
    listen 80 default_server;
    server_name ${DOMAIN:+$DOMAIN www.$DOMAIN} _;
    client_max_body_size 30M;
    gzip on;
    gzip_types text/css application/javascript image/svg+xml;
    location /static/ { alias ${APP_DIR}/staticfiles/; expires 30d; }
    location /media/  { alias ${APP_DIR}/media/; expires 30d; }
    location / {
        proxy_pass http://127.0.0.1:8003;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 120s;
    }
}
NGINX
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -sf /etc/nginx/sites-available/bbfweb /etc/nginx/sites-enabled/bbfweb
chmod o+x /opt "$APP_DIR" 2>/dev/null || true
sudo systemctl daemon-reload
sudo systemctl enable --now bbfweb >/dev/null
sudo systemctl restart bbfweb
sudo nginx -t -q && sudo systemctl restart nginx

echo "==> 7/7 Daily backup of database + uploads (keeps 30 days)"
( crontab -l 2>/dev/null | grep -v bbfweb_backup; echo "45 2 * * * cd $APP_DIR && sqlite3 db.sqlite3 \".backup backups/db-\$(date +\%F).sqlite3\" && tar czf backups/media-\$(date +\%F).tgz media && find backups -mtime +30 -delete # bbfweb_backup" ) | crontab -

if [ -n "$DOMAIN" ] && [ -n "$EMAIL" ]; then
  echo "==> HTTPS for $DOMAIN"
  sudo apt-get install -y -q certbot python3-certbot-nginx
  sudo certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos -m "$EMAIL" --redirect
  grep -q DJANGO_HTTPS .env || echo "DJANGO_HTTPS=1" >> .env
  sudo systemctl restart bbfweb
fi

sleep 2
CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1/ || true)
echo ""
echo "=================================================================="
echo " BBF Website is LIVE   (health check: HTTP $CODE)"
echo " Website:    http://${PUBLIC_IP}/"
echo " Dashboard:  http://${PUBLIC_IP}/dashboard/"
echo " Username:   admin"
echo " Password:   $(grep BBF_ADMIN_PASSWORD .env | cut -d= -f2)"
echo " (save this password; change it from Dashboard → Change password)"
echo "=================================================================="
