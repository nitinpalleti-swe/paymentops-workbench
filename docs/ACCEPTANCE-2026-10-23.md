# Approval and failure-boundary checkpoint — 2026-10-23

## Completed locally

- Added versioned synthetic review drafts and durable approval-audit events.
- The server owns the fixed `synthetic-reviewer-001` identity. It is a local demonstration identity, not authentication or authorization for deployment.
- Approval is transactional and versioned. Repeating the same approval version is idempotent; concurrent duplicate requests return the same approved draft and create one audit event.
- The React case view has a clearly labeled demo review-note panel. Approval accepts a demo note only; it never triggers payment activity.
- FastAPI now returns a bounded structured `provider_rate_limited` response for a 429-shaped provider failure and adds a generated `X-Request-Id` to responses. Existing timeout and invalid-output handling remain tested.

## Actual evidence

- Migration `V003__draft_approvals.sql` applied locally.
- CASE-003: save produced version 1; first and duplicate approval both returned approved version 2; database audit-event count was 1. A stale edit returned HTTP 409; an Alpha-case approval through Beta returned HTTP 404.
- CASE-004: two concurrent approval calls for expected version 1 both returned approved version 2; database audit-event count was 1.
- Spring tests: 9 passed. FastAPI tests: 7 passed. React production build passed.

## Pending

- A real shared total deadline spanning Spring retrieval, database work, and model calls is not implemented. Current bounds remain the existing Spring AI timeout and FastAPI adapter deadline.
- Real authentication and trusted tenant claims remain required before public deployment; the synthetic reviewer must be replaced.
