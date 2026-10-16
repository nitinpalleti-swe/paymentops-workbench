#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${DEPLOY_ENV_FILE:-$ROOT/infra/deploy.env}"
test -f "$ENV_FILE" || { echo "Missing $ENV_FILE; copy infra/deploy.env.example first." >&2; exit 2; }
set -a
. "$ENV_FILE"
set +a
test -n "${IMAGE_TAG:-}" || { echo "IMAGE_TAG is required." >&2; exit 2; }
docker compose --env-file "$ENV_FILE" -f "$ROOT/infra/compose.production.yaml" build
