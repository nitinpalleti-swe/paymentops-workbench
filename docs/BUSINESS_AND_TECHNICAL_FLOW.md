# Payment Investigation Workbench — Business and Technical Flow

**Scope:** a portfolio-quality, synthetic-data-only demonstration of how a payment-operations analyst can investigate an exception. It does not move money, connect to a payment rail, or make an automated financial decision.

## The business problem

An operations analyst needs to understand why a payment looks unusual: for example, it is delayed, duplicated, reversed, or missing an expected event. Today, the workbench gives the analyst one place to view the case, its ordered history, deterministic flags, and the policy evidence relevant to a review.

The result is a **review aid**, not a decision engine. A human remains responsible for interpreting evidence and choosing any real-world action.

## Business flow

```mermaid
flowchart TD
    A[Operations analyst] --> B[Select a synthetic tenant and payment case]
    B --> C[View payment facts and ordered event timeline]
    C --> D[See deterministic investigation flags]
    D --> E[Search eligible policy evidence]
    E --> F{Enough evidence for a review?}
    F -- No --> G[Show missing information or no evidence]
    F -- Yes --> H[Request structured investigation summary]
    H --> I[Show cited facts, suggested next step, and review status]
    G --> J[Human reviews and decides what to investigate next]
    I --> J
    J --> K[No payment movement or automated action]
```

Examples currently represented by recorded fixtures include delayed, duplicate, reversed, and missing-event scenarios. The cases are deliberately synthetic so they can be safely demonstrated and reviewed.

## One request end to end

```mermaid
sequenceDiagram
    participant Analyst
    participant Web as React web app
    participant API as Spring business API
    participant DB as PostgreSQL
    participant AI as FastAPI AI service

    Analyst->>Web: Open a synthetic case
    Web->>API: GET /api/cases/{caseId}
    API->>DB: Load tenant-scoped case, events, and facts
    DB-->>API: Recorded case data
    API-->>Web: Case detail, ordered timeline, rule flags

    Analyst->>Web: Search policy evidence
    Web->>API: GET /api/policies/search
    API->>DB: Apply tenant, effective-date, and version filters
    DB-->>API: Eligible policy excerpts
    API-->>Web: Evidence or explicit no-answer result

    Analyst->>Web: Request a review summary
    Web->>API: POST /api/investigations/{caseId}/summary
    API->>AI: Validated case facts and allowed source IDs
    AI-->>API: Schema-validated structured result
    API-->>Web: Review state, cited facts, missing info, next step
```

## Technical architecture

```mermaid
flowchart LR
    U[Browser] --> W[React<br/>apps/web]
    W -->|HTTP: case and policy APIs| S[Spring Boot<br/>services/api]
    S -->|SQL| P[(PostgreSQL + pgvector)]
    S -->|bounded HTTP request| A[FastAPI<br/>services/ai]
    A --> M[Deterministic mock adapter<br/>default for local tests]
    A -. optional future adapter .-> B[AWS Bedrock]
    F[Versioned synthetic fixtures] --> P
    F --> S
    C[Caddy reverse proxy<br/>optional AWS deployment] --> W
    C --> S
```

### Service boundaries

| Boundary | Responsibility | Why it exists |
| --- | --- | --- |
| React web app | Presents cases, timelines, evidence, and review state. | The browser is a user interface, not a trusted source of business rules. |
| Spring business API | Owns tenant checks, case/timeline rules, retrieval filters, and the public contract. | Keeps payment-domain logic and access rules in one enforceable place. |
| FastAPI AI service | Validates structured AI-shaped output, source IDs, timeouts, and provider failures. | Model output is untrusted until it passes the contract. |
| PostgreSQL/pgvector | Stores versioned synthetic facts, event histories, policies, and local retrieval data. | Evidence needs provenance, tenant scope, and effective-date controls. |
| Caddy (deployment only) | Terminates HTTPS and routes public web/API traffic. | The database and AI service remain private; Caddy is not business logic. |

The current local path is deterministic: React → Spring → FastAPI mock. PostgreSQL supplies the recorded facts and policy material. A future Bedrock adapter is optional and remains disabled for anonymous/public use.

## What is already working locally

- Versioned synthetic fixtures for two tenants, ten payment cases, event histories, and policy documents.
- Idempotent database migrations and seed loading.
- Spring case list/detail endpoints, ordered timelines, and deterministic rule flags.
- React views for cases, timelines, investigation states, and policy evidence.
- A FastAPI model-adapter contract with deterministic mock outcomes, structured errors, deadlines, and source-ID validation.
- Offline policy retrieval comparison with tenant/effective-version filtering and development query fixtures.
- Docker Compose for local PostgreSQL and a prepared, not deployed, single-host Compose/Caddy package.

## Pending work, in the intended order

| Priority | Pending item | What “done” means |
| --- | --- | --- |
| 1 | Local browser verification blocker | Identify the process holding port 5173, then load the web app on its expected port and manually verify the policy-evidence panel. This was intentionally paused after two focused repairs; it is not a claim that the browser path passed. |
| 2 | Grounded investigation flow | Combine deterministic case facts and retrieved policy excerpts into a review request while preserving citations and explicit insufficient-evidence states. |
| 3 | Tenant identity and access | Replace fixture-selected tenant context with trusted authentication/authorization claims before exposing anything beyond recorded scenarios. |
| 4 | Reusable AI Eval Gate | Add separated development and holdout examples, scoring, failure taxonomy, and reportable quality thresholds. Development examples must not be called held-out evaluation data. |
| 5 | Optional Bedrock verification | Select only an actually available configured model/inference profile; retain mock mode for tests; run limited, approved, sanitized smoke calls. |
| 6 | Optional AWS demo | Deploy the reviewed single-host baseline only after the account, region, domain/DNS, spending limit, alert recipient, and permissions are approved. |
| 7 | GitHub publishing | Choose repository owner/name and visibility, review the history for safe sharing, then add a remote and publish. Local Git history already exists; publishing is a separate action. |

## Technical direction: what to learn next

1. **Payment operations and event evidence:** distinguish an observed event from the actual state of a payment; study idempotency, timestamps, reversals, settlement versus authorization, and missing-event investigation.
2. **API and distributed-system boundaries:** practice contracts, CORS, HTTP deadlines, retries, health checks, and structured failure states. A timeout is not proof that a payment failed.
3. **Retrieval with controls:** learn chunking, metadata filters, embeddings, recall, precision, and why tenant/effective-date filtering must happen before evidence reaches a model.
4. **Trustworthy AI integration:** separate schema validity from factual correctness. A valid response can still be wrong, unsupported, or irrelevant; citations and human review reduce but do not eliminate that risk.
5. **Evaluation design:** keep development fixtures separate from holdout fixtures, define expected facts/source IDs, and record measurable failure categories rather than relying on a few impressive examples.
6. **Deployment fundamentals:** learn DNS, TLS, reverse proxies, private service ports, persistent volumes, backups, observability, and the availability limits of one EC2 host.

## Your next decision is optional

You do **not** need AWS or GitHub set up to continue the day-by-day prompts. The recommended next local step is the port-5173 browser verification, followed by the grounded investigation flow.

When you are ready for an online demo, provide or approve only these items—never credentials in the repository or chat:

- AWS account/session access with a selected region and a monthly budget cap.
- A domain you control and DNS access, or an explicit decision to defer a custom domain.
- An email address for the billing alert and permission to create the alert.
- The GitHub owner/repository name and whether the repository should be public or private.

Until then, the local project remains a useful, reproducible portfolio baseline.
