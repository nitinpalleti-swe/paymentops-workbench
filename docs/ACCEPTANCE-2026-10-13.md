# Acceptance evidence — 2026-10-13

All data below is local and synthetic. No Bedrock, paid model, AWS service, or money-moving endpoint was called.

## Offline tests

```text
$ make test
Vite production build: 29 modules
Spring tests: 7 passed
FastAPI tests: 5 passed
```

FastAPI coverage includes a valid deterministic response, unknown input source ID rejection (`422`), malformed adapter output becoming `provider_error`, and a simulated adapter timeout becoming `provider_error` with `provider_timeout`.

The first run exposed one focused compatibility repair: the retained Python `3.9.6` environment cannot evaluate `BoundaryError | None`. Replacing that annotation with `Optional[BoundaryError]` made the tests pass. No second repair was needed.

## Live local request path

Commands run after starting Colima and the retained local PostgreSQL 17/pgvector container:

```bash
make db-up
make db-seed
make dev-ai
make dev-api
make dev-web
curl --fail --silent http://localhost:8000/health
curl --fail --silent http://localhost:8080/actuator/health
curl --fail --silent -X POST 'http://localhost:8080/api/cases/CASE-003/analysis?tenantId=TENANT-ALPHA'
curl --fail --silent -X POST 'http://localhost:8080/api/cases/CASE-008/analysis?tenantId=TENANT-BETA'
```

- Both health endpoints returned `UP`.
- `CASE-003` returned `state: success`, `issue_category: DUPLICATE_EVENT`, and event/policy-cited facts including `CASE-003-c`, `CASE-003-d`, and `POL-DUPLICATE@1`.
- `CASE-008` returned `state: insufficient_evidence`, `issue_category: NO_EVENTS`, `missing_info: ["Recorded event timeline"]`, and `review_status: required`.

## Browser observation

At `http://localhost:5173`, selected `CASE-003` and clicked **Run deterministic adapter review**. The visible UI showed `success`, `required`, its cited facts, and `deterministic-mock`.

Switched to Synthetic Beta, selected `CASE-008`, and clicked the same button. The visible UI showed `insufficient_evidence`, `required`, `Request the missing synthetic event history before interpretation.`, and `Missing information: Recorded event timeline`.

## Hygiene

`git diff --check` completed successfully before documentation changes. The final check is recorded in the session commands before commit. Local API, web, AI, database container, and Colima were stopped after verification; the named database volume was retained.
