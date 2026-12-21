#!/usr/bin/env bash
# On the prepared Ubuntu host, from a fresh release directory owned by twiggy.
set -euo pipefail
[[ $1 =~ ^[0-9.]+$ && $2 =~ ^[0-9a-f]{7,40}$ ]]
export DATABASE_URL=postgresql+psycopg:///twiggy PYTHONPATH=backend
runuser -u twiggy -- /opt/twig-env/bin/uv sync --locked --no-dev --no-install-project
runuser -u twiggy -- .venv/bin/alembic upgrade head
if [[ ! -L /srv/twiggy/current ]]; then
  runuser -u twiggy -- .venv/bin/python -m twiggy.seed
fi
printf 'PUBLIC_ORIGIN=https://%s\nRELEASE=%s\n' "$1" "$2" >/etc/twiggy-env
install -m644 deploy/*.service /etc/systemd/system/
sed "s/DEMO_IP/$1/g" deploy/nginx.conf >/etc/nginx/sites-available/twiggy
ln -sfn /etc/nginx/sites-available/twiggy /etc/nginx/sites-enabled/default
nginx -t
ln -sfn "$PWD" /srv/twiggy/current
systemctl daemon-reload
systemctl enable --now genie.service
curl -fsS --retry 10 --retry-delay 2 --retry-all-errors http://127.0.0.1:8087/health
systemctl enable twiggy.service
systemctl restart twiggy.service
for attempt in {1..30}; do
 if curl -fsS http://127.0.0.1:8000/ready; then
   systemctl reload nginx
   exit 0
 fi
 sleep 1
done
exit 1
