# Grounded investigation acceptance — 2026-10-21

## Scope

Completed the previously preserved offline grounded-investigation slice. No AWS resource, Bedrock request, paid provider call, credential change, or payment action occurred.

## Contract behavior

- Spring retrieves case-linked policy sections only after tenant-scope, effective-date, and superseding-version eligibility checks.
- Each selected policy excerpt is a review fact cited by an immutable section source ID.
- Rule flags retain their deterministic event citations and add the retrieved policy section citation when it is eligible.
- When recorded events exist but eligible policy evidence does not, Spring returns `insufficient_evidence` without calling FastAPI.
- When neither events nor eligible policy evidence exist, Spring returns an explicit grounding result before a model-facing request is created.

## Actual verification evidence

- `cd services/api && mvn test` — exit 0: 9 Spring tests passed.
- `make test` — exit 0: Vite production build (29 modules), Spring 9 tests, and FastAPI 6 tests passed offline.
- `make policy-check` — exit 0: eight policy sections re-ingested idempotently with provenance, scope, version, and dimension checks.
- Local-only request: `POST /api/cases/CASE-003/analysis?tenantId=TENANT-ALPHA` returned `success`, `DUPLICATE_EVENT`, `required`, and source `deterministic-mock`. The response included event-cited status/timeline facts, the duplicate-event flag cited by `CASE-003-c`, `CASE-003-d`, and `POL-DUPLICATE@1#rule`, plus source-cited duplicate and Alpha review policy excerpts.
- Browser at `http://localhost:5173`: CASE-003 displayed the cited facts and the deterministic mock’s human-review-required result.

## Learning note

Schema-valid output is not automatically factually correct. Grounding narrows the AI-facing context to versioned, tenant-eligible evidence and exposes citations for review; the human still decides whether those facts actually explain the case.
