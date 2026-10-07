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

## Browser → Spring

`POST /api/investigations/analyze`

```json
{
  "caseId": "CASE-DEMO-001",
  "amountMinor": 12500,
  "currency": "USD",
  "paymentStatus": "FAILED",
  "failureCode": "PROCESSOR_TIMEOUT"
}
```

Spring validates required fields, a non-negative minor-unit amount, and a three-letter currency before forwarding the request.

## Spring → FastAPI

`POST /v1/analyze` uses the same fields. The boundary is separately modeled in each service so it can evolve deliberately.

## Response

```json
{
  "caseId": "CASE-DEMO-001",
  "recommendation": "RETRY_LATER",
  "summary": "Synthetic timeout case; retry after the processor recovers.",
  "evidence": ["payment_status=FAILED", "failure_code=PROCESSOR_TIMEOUT"],
  "source": "deterministic-mock"
}
```

No endpoint authorizes, captures, refunds, or otherwise moves money.
