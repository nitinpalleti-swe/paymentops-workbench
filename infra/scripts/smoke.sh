#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENV_FILE="${DEPLOY_ENV_FILE:-$ROOT/infra/deploy.env}"
test -f "$ENV_FILE" || { echo "Missing $ENV_FILE" >&2; exit 2; }
set -a
. "$ENV_FILE"
set +a
base="https://${DEPLOY_DOMAIN}"
curl --fail --silent --show-error "$base/api/cases/CASE-003?tenantId=TENANT-ALPHA" \
  | grep -q 'CASE-003'
printf 'PASS: HTTPS proxy returned a synthetic case.\n'
