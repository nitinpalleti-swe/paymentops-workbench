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

## Review drafts and approval: Browser → Spring → PostgreSQL

One draft per tenant and case. All three calls take `?tenantId=`, which is caller-supplied and not authorization.

- `GET /api/cases/{caseId}/draft` returns the draft, or `404` when there is none.
- `POST /api/cases/{caseId}/draft` with `{"note": "...", "expectedVersion": 1}` creates or updates it. The note is 1–2000 characters. Omit `expectedVersion` (or send `0`) for the first save. A stale version or an already approved draft returns `409`.
- `POST /api/cases/{caseId}/draft/approve` with `{"expectedVersion": 1}` approves that exact version and writes one row to `investigation_approval_events` in the same transaction. Repeating the same call returns the approved draft without a second event; any other version returns `409`.

Response fields: `draftId`, `tenantId`, `caseId`, `authorId`, `note`, `version`, `reviewStatus` (`DRAFT` or `APPROVED`), `reviewerId`. Author and reviewer are both the constant `synthetic-reviewer-001`, so this shows version control and an audit record, not separation of duties.

## Optional Bedrock Converse adapter

The FastAPI service defaults to `PAYMENTOPS_ADAPTER_MODE=mock`. In that mode it imports no AWS credential, contacts no AWS endpoint, and remains the only mode used by automated tests.

`PAYMENTOPS_ADAPTER_MODE=bedrock` requires all of the following environment-only settings:

- `BEDROCK_REGION`: the deliberately selected AWS Region.
- `BEDROCK_MODEL_ID`: an ID discovered in that Region using the account's standard AWS SDK credential chain. It can be a compatible foundation model or inference profile ID; it is never guessed or checked into this repository.
- Optional bounds: `BEDROCK_MAX_OUTPUT_TOKENS` (default `256`, maximum `1024`) and `BEDROCK_TIMEOUT_SECONDS` (default `8`). The outer FastAPI deadline defaults to 9 seconds in Bedrock mode.

The adapter uses `boto3.client("bedrock-runtime")` and `Converse` with the default AWS credential chain. It submits one system instruction and one JSON payload containing only synthetic source-cited facts. Temperature is `0`, output is bounded by `maxTokens`, the SDK's own retry is disabled, and the adapter allows at most one retry for `InternalServerException`, `ModelNotReadyException`, `ServiceUnavailableException`, or `ThrottlingException`.

The model is prompted to return one JSON object conforming to this contract. The existing output validator still enforces schema, matching `case_id`, and allowed evidence IDs. A real result records safe operational metadata in `model_run`: provider, discovered model/profile ID, selected Region, prompt version (`payment-investigation-summary-v1`), output bound, input/output/total tokens, measured latency, and retry count. It never records credentials or full prompt content.

To discover models after configuring a Region and credentials, use the AWS-recommended control-plane calls, then deliberately export exactly one selected ID before any smoke request:

```bash
aws bedrock list-inference-profiles --region "$BEDROCK_REGION"
aws bedrock list-foundation-models --region "$BEDROCK_REGION" --by-output-modality TEXT
export PAYMENTOPS_ADAPTER_MODE=bedrock
export BEDROCK_REGION=your-selected-region
export BEDROCK_MODEL_ID=an-id-returned-by-the-discovery-command
```

Run no more than three synthetic smoke requests after verifying the model's Converse support and spend approval. Token counts measure pieces of text processed or generated, while a context limit is the model-specific ceiling on the combined prompt/history and output. A fixed temperature reduces but does not guarantee identical outputs; provider/model revisions and decoding can still vary. Mocked tests verify boundary behavior, not a real model's factual accuracy, refusal behavior, format reliability, latency, or cost.
