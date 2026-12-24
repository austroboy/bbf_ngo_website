#!/bin/bash
# ------------------------------------------------------------------
#  One-time server setup for BBF Connect (Bright Bangladesh Forum website)
#  (Ubuntu 22.04 / 24.04).  Usage:  bash setup_server.sh
#  Optional env:  REPO=<git url>  DOMAIN=brightbangladeshforum.org  EMAIL=you@x.org
# ------------------------------------------------------------------
set -e
REPO="${REPO:-https://github.com/austroboy/bbf_ngo_website.git}"
APP_DIR=/opt/bbfweb
RUN_USER="$(whoami)"

echo "==> 1/6 Installing system packages"
sudo apt-get update -y -q
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -q python3 python3-venv python3-pip git nginx sqlite3 curl \
  libjpeg-dev zlib1g-dev

echo "==> 2/6 Getting the code"
sudo mkdir -p "$APP_DIR" && sudo chown "$RUN_USER:$RUN_USER" "$APP_DIR"
if [ -d "$APP_DIR/.git" ]; then git -C "$APP_DIR" pull --ff-only; else git clone "$REPO" "$APP_DIR"; fi
cd "$APP_DIR"

echo "==> 3/6 Python environment"
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt

echo "==> 4/6 Configuration"
touch .env && chmod 600 .env
if [ -n "$DOMAIN" ] && ! grep -q "^DJANGO_ALLOWED_HOSTS=" .env; then
  PUBLIC_IP="$(curl -s --max-time 5 http://checkip.amazonaws.com || hostname -I | awk '{print $1}')"
  echo "DJANGO_ALLOWED_HOSTS=${PUBLIC_IP},localhost,127.0.0.1,$DOMAIN,www.$DOMAIN" >> .env
  echo "DJANGO_CSRF_ORIGINS=http://${PUBLIC_IP},http://$DOMAIN,https://$DOMAIN,https://www.$DOMAIN" >> .env
  echo "SITE_URL=https://$DOMAIN" >> .env
fi

echo "==> 5/6 App service (gunicorn) + web server (nginx)"
sudo tee /etc/systemd/system/bbfweb.service >/dev/null <<UNIT
[Unit]
Description=Bright Bangladesh Forum website
After=network.target

[Service]
User=${RUN_USER}
WorkingDirectory=${APP_DIR}
ExecStart=${APP_DIR}/.venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8003 --workers 3 --threads 2 --timeout 120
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

echo "==> 6/6 Content, admin user, scheduled jobs"
bash deploy/update.sh

if [ -n "$DOMAIN" ] && [ -n "$EMAIL" ]; then
  echo "==> HTTPS for $DOMAIN"
  sudo apt-get install -y -q certbot python3-certbot-nginx
  sudo certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos -m "$EMAIL" --redirect
  grep -q DJANGO_HTTPS .env || echo "DJANGO_HTTPS=1" >> .env
  sudo systemctl restart bbfweb
fi

