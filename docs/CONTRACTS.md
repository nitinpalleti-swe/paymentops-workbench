# Contracts

All examples are synthetic.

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
