#!/usr/bin/env bash
set -euo pipefail

AI_URL="${AI_BASE_URL:-http://localhost:8000}"
API_URL="${API_BASE_URL:-http://localhost:8080}"

curl --fail --silent "${AI_URL}/health" >/dev/null
curl --fail --silent "${API_URL}/actuator/health" >/dev/null

response="$({ curl --fail --silent \
  -X POST "${API_URL}/api/investigations/analyze" \
  -H 'Content-Type: application/json' \
  --data '{"caseId":"CASE-DEMO-001","amountMinor":12500,"currency":"USD","paymentStatus":"FAILED","failureCode":"PROCESSOR_TIMEOUT"}'; } 2>&1)"

case "${response}" in
  *'"recommendation":"RETRY_LATER"'*'"source":"deterministic-mock"'*)
    printf 'PASS: Spring returned the deterministic Python recommendation.\n'
    ;;
  *)
    printf 'FAIL: unexpected response: %s\n' "${response}" >&2
    exit 1
    ;;
esac
