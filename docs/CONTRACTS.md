# Contracts

All examples are synthetic.

## Case browser → Spring → PostgreSQL

- `GET /api/cases?tenantId=TENANT-ALPHA` returns an array ordered by case ID.
- `GET /api/cases/{caseId}?tenantId=TENANT-ALPHA` returns `paymentCase`, `events`, `flags`, and `policies`.
- Missing/blank tenant: `400`. Unknown tenant list: `200` with `[]`. Missing or wrong-tenant case: `404`.
- Case fields: `tenantId`, `caseId`, `title`, `amountMinor` (integer minor units), `currency`, `paymentStatus`, `observedAt` (UTC), `fixtureVersion`.
- Events: `eventId` (delivery identity), `providerEventId`, `eventType`, `occurredAt`, `receivedAt`; ordered ascending by occurrence, receipt, event ID.
- Flags: `code`, `explanation`, `policySourceId` (`POL-ID@version`), `eventIds`. Empty evidence list means no timeline exists.
- Policies: `policyId`, integer `version`, `effectiveDate`, `title`, `body`. Exact case-associated versions effective by observation date are returned.

The detail's database reads share a repeatable-read transaction. The caller-supplied tenant scopes SQL but is not authenticated authorization. This local demo must not be exposed as a production multi-tenant service. No model call occurs on this path.

## Case review: Browser → Spring → FastAPI

`POST /api/cases/{caseId}/analysis?tenantId=TENANT-ALPHA` has no browser-supplied facts. Spring re-reads the tenant-scoped case, deterministic ordered timeline, flags, and effective policy versions. It creates the model-facing request, so the browser cannot nominate evidence.

Spring sends this JSON to `POST /v1/analyze`:

```json
{
  "case_id": "CASE-003",
  "issue_category": "DUPLICATE_EVENT",
  "facts": [
    {"fact_id": "recorded_payment_status", "value": "SETTLED", "source_ids": ["EVT-003-A"]},
    {"fact_id": "rule_flag_DUPLICATE_EVENT", "value": "...", "source_ids": ["EVT-003-A", "POL-DUPLICATE@1"]}
  ],
  "allowed_source_ids": ["EVT-003-A", "POL-DUPLICATE@1"]
}
```

`allowed_source_ids` is an internal boundary control, not a UI field. FastAPI rejects request facts that cite an unknown ID. Its adapter returns untrusted raw data; FastAPI validates required response fields, the matching `case_id`, and every output fact's `source_ids` against that allowed set before responding.

```json
{
  "case_id": "CASE-003",
  "state": "success",
  "issue_category": "DUPLICATE_EVENT",
  "facts": [{"fact_id": "recorded_payment_status", "value": "SETTLED", "source_ids": ["EVT-003-A"]}],
  "missing_info": [],
  "next_step": "Human reviewer should assess the cited synthetic facts and policy context.",
  "review_status": "required",
  "source": "deterministic-mock",
  "error": null
}
```

`state` is exactly `success`, `insufficient_evidence`, or `provider_error`. A timeout, adapter exception, or malformed adapter output becomes a structured `provider_error`; it is never converted to a success response. Spring has a 750 ms configurable connect/read deadline (`AI_DEADLINE_MS`), and FastAPI applies a 250 ms adapter deadline in this local mock.

Schema validity is not factual correctness: it proves fields, identifiers, and allowed citations have the expected shape, not that a conclusion about a payment is true. The deterministic facts remain visible in the UI for human review. FastAPI's endpoint is async so it can await the bounded adapter operation without blocking its event loop; the mock's potentially blocking adapter work is moved to a worker thread. Spring's synchronous HTTP client has explicit timeouts, so a missing provider cannot tie up a request indefinitely.

No endpoint authorizes, captures, refunds, or otherwise moves money.
