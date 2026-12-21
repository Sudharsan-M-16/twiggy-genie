#!/usr/bin/env bash
# Run on a disposable Linux Docker runner only. All published ports are loopback.
set -euo pipefail
network="twiggy-ci-$$"
app="app-$$"
db="db-$$"
docker network create "$network"
cleanup() {
  docker rm -f "$app" "$db" >/dev/null 2>&1 || true
  docker network rm "$network" >/dev/null
}
trap cleanup EXIT
docker build -t twiggy-ci .
export POSTGRES_PASSWORD
POSTGRES_PASSWORD="$(openssl rand -hex 24)"
export DATABASE_URL="postgresql+psycopg://postgres:$POSTGRES_PASSWORD@$db:5432/postgres"
docker run -d --name "$db" --network "$network" -e POSTGRES_PASSWORD postgres:16
for attempt in {1..30}; do
  if docker exec "$db" pg_isready -h 127.0.0.1 -U postgres; then break; fi
  sleep 1
done
docker run --rm --network "$network" -e DATABASE_URL twiggy-ci alembic upgrade head
docker run --rm --network "$network" -e DATABASE_URL twiggy-ci python -m twiggy.seed
docker run -d --name "$app" --network "$network" -p 127.0.0.1:8000:8000 -e DATABASE_URL twiggy-ci
probe() {
  curl --retry 15 --retry-all-errors --retry-delay 1 -fsS http://127.0.0.1:8000/ready
  uv run --locked python scripts/discover.py > "$RUNNER_TEMP/discovery.json"
  diff -u artifacts/tools.json "$RUNNER_TEMP/discovery.json"
}
probe
docker restart "$app"
probe
uv run --locked python evals/synthetic.py --out "$RUNNER_TEMP/container"
