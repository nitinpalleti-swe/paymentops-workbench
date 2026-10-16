#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${DEPLOY_ENV_FILE:-$ROOT/infra/deploy.env}"
TARGET_TAG="${1:?Usage: rollback-app.sh <previous-image-tag>}"
test -f "$ENV_FILE" || { echo "Missing $ENV_FILE" >&2; exit 2; }
IMAGE_TAG="$TARGET_TAG" docker compose --project-name paymentops --env-file "$ENV_FILE" -f "$ROOT/infra/compose.production.yaml" \
  up -d --no-build caddy api ai
printf 'Application containers rolled back to %s. Database migrations are intentionally not reversed.\n' "$TARGET_TAG"
