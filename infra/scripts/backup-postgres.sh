#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${DEPLOY_ENV_FILE:-$ROOT/infra/deploy.env}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/paymentops}"
test -f "$ENV_FILE" || { echo "Missing $ENV_FILE" >&2; exit 2; }
mkdir -p "$BACKUP_DIR"
timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
docker compose --project-name paymentops --env-file "$ENV_FILE" -f "$ROOT/infra/compose.production.yaml" \
  exec -T postgres pg_dump -U "$(sed -n 's/^POSTGRES_USER=//p' "$ENV_FILE")" -Fc "$(sed -n 's/^POSTGRES_DB=//p' "$ENV_FILE")" \
  > "$BACKUP_DIR/paymentops-$timestamp.dump"
find "$BACKUP_DIR" -type f -name 'paymentops-*.dump' -mtime +14 -delete
printf 'Created encrypted-storage-ready database dump: %s\n' "$BACKUP_DIR/paymentops-$timestamp.dump"
