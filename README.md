# Payment Investigation Workbench

A local-first, synthetic-data-only workbench for investigating payment exceptions and evaluating AI-assisted review behavior before promotion. It demonstrates the backend concerns that matter in a real payment-operations system—ordered evidence, tenant-scoped reads, versioned policy provenance, failure boundaries, approvals, and evaluation gates—without connecting to payment rails or moving money.

**Local demo:** [http://localhost:5173](http://localhost:5173) after the quick start below. The source repository is public; there is no public demo deployment yet.

**UI evidence:** local acceptance on 2026-10-30 loaded `CASE-003`, showing a `DUPLICATE_EVENT` flag, the two duplicated provider deliveries, and policy `POL-DUPLICATE@1`. The screenshot remains uncommitted; see [publication evidence](docs/ACCEPTANCE-2026-10-30.md).

## The problem

Payment investigation is an evidence problem, not a text-generation problem. An operator needs to see recorded event history, the policy revision in force at that time, missing information, and a clear human-review boundary. This project makes those facts deterministic first, then places any AI behavior behind typed contracts, source-ID validation, timeouts, and an evaluation gate.

## What is built

| Area | Evidence in this repository |
| --- | --- |
| Investigation workbench | React case browser; 10 synthetic cases, ordered timelines, rule flags, and versioned policies. |
| Business API | Spring Boot tenant-scoped case/policy APIs, PostgreSQL transactions, request budgets, and structured failures. |
| AI boundary | FastAPI schema validation and deterministic mock by default; optional Bedrock adapter is disabled unless separately configured. |
| Evidence retrieval | Keyword and offline-only vector-fixture paths with policy provenance, tenant/effective-date filters, and source citations. |
| Approval workflow | Versioned synthetic review drafts, optimistic concurrency, and one durable approval audit event, recorded under a fixed synthetic reviewer. |
| Eval Gate | Versioned development/held-out/adversarial fixtures, reusable offline reports, metrics, and a release-evaluation provenance block. |
| Operations | Docker Compose, private production service ports, Caddy plan, backup/rollback preparation, and a read-only release runbook. |

## Architecture

```text
React operator UI
        |
        v
Spring Boot business API ---- PostgreSQL + pgvector
        |
        v
FastAPI AI boundary ---- deterministic mock (default)
        |
        +---- optional Bedrock Converse adapter (not configured or called)
```

The browser never provides evidence to the AI service. Spring re-reads the synthetic case, ordered events, rule flags, and eligible policy text, then FastAPI validates both the request and response source IDs. See [contracts](docs/CONTRACTS.md) for the exact API boundary.

## Quick start

Prerequisites: Node 22.5.1, Java 21+ with Maven, Python 3.9+ for FastAPI plus Python 3.12 for local scripts, Docker Compose/Colima, `make`, and `curl`. Exact pinned versions are in [project status](docs/STATUS.md).

```bash
make setup
colima start
make db-up
make db-seed
make policy-ingest

# Terminal 1
make dev-api

# Terminal 2
make dev-web
```

Open [http://localhost:5173](http://localhost:5173), choose **CASE-003**, and inspect the duplicate-delivery evidence. Optionally start `make dev-ai` to exercise the source-cited deterministic review boundary.

Stop with Ctrl-C in the API/web terminals, then `make db-down`; this preserves no tracked secret or production data.

## Measured local results

| Check | Actual result | Meaning |
| --- | --- | --- |
| `make test` | React build, 10 Spring tests, 7 FastAPI tests passed | Contract and service regression coverage, offline. |
| `make evals-check` | 30 development, 20 held-out, 10 adversarial cases separated | Fixture structure and split isolation. |
| `make eval-gate-check` | Two offline fixture endpoints passed expected checks | Reusable configuration and error accounting. |
| `make performance-check` | 60 mock requests at concurrency 4 | Cached immutable context p50/p95 `0.0150/0.0217 ms`; mock-only, not provider capacity. |
| Release-eval preflight | `PENDING` by design | Held-out set is not run through the label-aware mock. |

Full commands, raw boundaries, and limitations are recorded in [STATUS.md](docs/STATUS.md) and the dated acceptance notes under `docs/`.

## Important design decisions

1. **Facts before AI:** timelines, flags, policy eligibility, and citations are deterministic and visible independently of a model.
2. **Fail closed at service boundaries:** unknown source IDs, malformed outputs, provider deadlines, and rate limits become explicit review-required states—not synthetic success.
3. **Hold out the holdout:** the deterministic fixture uses `expected_facts`, so it is ineligible for release evaluation. The release preflight fingerprints 20 held-out and 10 adversarial cases without consuming their one-time run.

## Known limitations

- This is a local synthetic demonstration, not a payment system, production tenancy implementation, or automated financial decision maker.
- Tenant selection is caller-controlled and is **not** authentication or authorization.
- Author and reviewer are the same hard-coded synthetic identity, so an approval does not prove that a second person reviewed anything. The draft and approval endpoints have no automated tests yet.
- Vector retrieval uses a deterministic offline fixture, not a semantic embedding-quality claim.
- Bedrock, a public AWS demo, and the held-out evaluation remain unverified and blocked on the documented access, budget, independent-adapter, and human-review gates.
- The local logical restore and application-only rollback rehearsals passed once on 2026-11-01. This is not an AWS snapshot restore, HA, or recovery-time guarantee.

## Explore the implementation

- [API contracts](docs/CONTRACTS.md)
- [Evaluation Gate](evals/README.md)
- [Release-evaluation report](docs/RELEASE_EVALUATION_REPORT.md)
- [Release runbook](docs/RELEASE_RUNBOOK.md)
- [Deployment plan](infra/EC2_DEPLOYMENT_PLAN.md)
- [Business and technical flow](docs/BUSINESS_AND_TECHNICAL_FLOW.md)

## Publication status

Source is publicly available at [github.com/nitinpalleti-swe/paymentops-workbench](https://github.com/nitinpalleti-swe/paymentops-workbench). The verified `main` history was pushed on 2026-10-31. No `v1.0.0` tag was created: independent held-out evaluation and human review gates remain pending. No AWS deployment or public demo URL exists.
