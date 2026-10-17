#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${DEPLOY_ENV_FILE:-$ROOT/infra/deploy.env}"
COMPOSE=(docker compose --project-name paymentops --env-file "$ENV_FILE" -f "$ROOT/infra/compose.production.yaml")
test -f "$ENV_FILE" || { echo "Missing $ENV_FILE; copy infra/deploy.env.example first." >&2; exit 2; }
set -a
. "$ENV_FILE"
set +a
"${COMPOSE[@]}" config -q
"${COMPOSE[@]}" build
"${COMPOSE[@]}" up -d postgres
COMPOSE_FILE="$ROOT/infra/compose.production.yaml" COMPOSE_PROJECT_NAME=paymentops python3 "$ROOT/scripts/database.py" migrate
COMPOSE_FILE="$ROOT/infra/compose.production.yaml" COMPOSE_PROJECT_NAME=paymentops python3 "$ROOT/scripts/database.py" seed
COMPOSE_FILE="$ROOT/infra/compose.production.yaml" COMPOSE_PROJECT_NAME=paymentops python3 "$ROOT/scripts/policy_ingest.py"
"${COMPOSE[@]}" up -d --remove-orphans
"$ROOT/infra/scripts/smoke.sh"
