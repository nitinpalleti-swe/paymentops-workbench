#!/usr/bin/env bash
set -euo pipefail

# Backup the local demo database and restore it into a disposable container.
# It never writes to the live paymentops-workbench volume or publishes a port.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BACKUP_DIR="${RECOVERY_BACKUP_DIR:-$ROOT/infra/backups}"
IMAGE="pgvector/pgvector:0.8.6-pg17-bookworm"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
DUMP="$BACKUP_DIR/paymentops-rehearsal-$STAMP.dump"
CONTAINER="paymentops-recovery-rehearsal-$STAMP"
VOLUME="paymentops_recovery_rehearsal_$STAMP"
POSTGRES_DB="${POSTGRES_DB:-paymentops}"
POSTGRES_USER="${POSTGRES_USER:-paymentops}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-paymentops_local_only}"

cleanup() {
  docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
  docker volume rm "$VOLUME" >/dev/null 2>&1 || true
}
trap cleanup EXIT
mkdir -p "$BACKUP_DIR"
umask 077

docker compose exec -T postgres pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB" > "$DUMP"
test -s "$DUMP"
docker volume create "$VOLUME" >/dev/null
docker run -d --name "$CONTAINER" --network none \
  -e POSTGRES_DB="$POSTGRES_DB" -e POSTGRES_USER="$POSTGRES_USER" -e POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
  -v "$VOLUME:/var/lib/postgresql/data" "$IMAGE" >/dev/null
for _ in $(seq 1 30); do
  if docker exec "$CONTAINER" pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null; then break; fi
  sleep 1
done
docker exec "$CONTAINER" pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null
if ! docker exec "$CONTAINER" psql -X -A -t -U "$POSTGRES_USER" -d postgres \
  -c "SELECT 1 FROM pg_database WHERE datname='$POSTGRES_DB'" | grep -qx 1; then
  docker exec "$CONTAINER" createdb -U "$POSTGRES_USER" "$POSTGRES_DB"
fi
docker cp "$DUMP" "$CONTAINER:/tmp/rehearsal.dump"
docker exec "$CONTAINER" pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists /tmp/rehearsal.dump

tables="schema_migrations fixture_releases tenants payment_cases payment_events policies case_policies policy_source_releases policy_sections policy_embedding_cache investigation_drafts investigation_approval_events"
for table in $tables; do
  live="$(docker compose exec -T postgres psql -X -A -t -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT count(*) FROM $table")"
  restored="$(docker exec "$CONTAINER" psql -X -A -t -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT count(*) FROM $table")"
  test "$live" = "$restored" || { echo "Row-count mismatch for $table: live=$live restored=$restored" >&2; exit 1; }
done
live_migrations="$(docker compose exec -T postgres psql -X -A -t -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c 'SELECT string_agg(version || chr(58) || checksum, chr(44) ORDER BY version) FROM schema_migrations')"
restored_migrations="$(docker exec "$CONTAINER" psql -X -A -t -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c 'SELECT string_agg(version || chr(58) || checksum, chr(44) ORDER BY version) FROM schema_migrations')"
test "$live_migrations" = "$restored_migrations" || { echo "Migration checksum mismatch after restore" >&2; exit 1; }
printf 'PASS: backup %s restored into isolated container; row counts and migration checksums match.\n' "$DUMP"
