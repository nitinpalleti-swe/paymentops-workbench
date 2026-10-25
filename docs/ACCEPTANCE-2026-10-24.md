# Day 13 failure boundaries — 2026-10-24

- Added a request-scoped budget and a generated request ID for every Spring request.
- Retrieval applies the remaining budget to PostgreSQL with transaction-local `statement_timeout`; the FastAPI call uses the same request's remaining time, bounded further by its existing AI limit.
- Expired budgets become HTTP 504-style `request_deadline_exceeded` responses. Database exceptions become structured, retryable `database_unavailable` responses that state no approval was completed.
- FastAPI keeps deterministic timeout, malformed-output, and rate-limit handling; rate-limit responses carry `provider_rate_limited` and an `X-Request-Id`.

Actual evidence: `make test` passed: React production build, 10 Spring tests (including deterministic expired-budget coverage), and 7 FastAPI tests.

No tool calls exist in this baseline, so none can consume or retry within the budget. The only live AI mode remains disabled by default; no provider, AWS, credential, or payment call occurred.
