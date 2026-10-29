#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${DEPLOY_ENV_FILE:-$ROOT/infra/deploy.env}"
TARGET_TAG="${1:?Usage: rollback-app.sh <previous-image-tag>}"
COMPOSE_FILE="${COMPOSE_FILE:-$ROOT/infra/compose.production.yaml}"
COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-paymentops}"
ROLLBACK_SERVICES="${ROLLBACK_SERVICES:-caddy api ai}"
test -f "$ENV_FILE" || { echo "Missing $ENV_FILE" >&2; exit 2; }
IMAGE_TAG="$TARGET_TAG" docker compose --project-name "$COMPOSE_PROJECT_NAME" --env-file "$ENV_FILE" -f "$COMPOSE_FILE" \
  up -d --no-build $ROLLBACK_SERVICES
printf 'Application containers rolled back to %s. Database migrations are intentionally not reversed.\n' "$TARGET_TAG"
