# Payment Investigation Workbench

A local-first portfolio project for investigating **synthetic payment cases** and for building a reusable AI evaluation gate. It never initiates or moves money. Today's vertical slice sends one synthetic case from a minimal React UI through a Spring Boot business API to a deterministic FastAPI mock. No Bedrock or other paid service is called.

## Service boundaries

- `apps/web` (port `5173`) owns the operator experience. It collects a synthetic case and calls only the Spring API.
- `services/api` (port `8080`) owns business-facing contracts, validation, and orchestration. It is the trust boundary between the browser and AI service.
- `services/ai` (port `8000`) owns model-facing behavior. For now it implements a deterministic rules-based mock with a stable response contract.
- PostgreSQL + pgvector (port `5432`) is provisioned for later persistence/evaluation work but is deliberately not on today's request path.

## Prerequisites

- Node.js 18+ or 20+ (this repo was verified with Node `22.5.1`) and npm `10.8.2`
- Java 21 and Maven 3.6.3+ (compiled with `--release 21`; Maven `3.9.15` ran on JDK `25.0.2`)
- Python 3.9+ for the currently pinned FastAPI line (verified with Python `3.9.6`; Homebrew Python `3.12.15` is installed for the next controlled upgrade)
- Docker with Compose for PostgreSQL (verified with Colima `0.10.3`, Docker CLI `29.8.2`, and Compose `5.6.0`)
- `make` and `curl`

Current Vite releases require newer Node patch levels, so the repo intentionally pins Vite 6, whose official compatibility guidance includes Node 18, 20, and 22. Spring Boot 3.5.16 supports Java 17–25 and Maven 3.6.3+. FastAPI is pinned to the last project-selected Python 3.9-compatible line because the current FastAPI release requires Python 3.10+.

Keep private career notes in a local `private/` directory. The directory is ignored by Git.

## First setup

```bash
cp .env.example .env
make setup
```

The `.env` copy is optional for today's path; checked-in local defaults are already safe and synthetic.

## Start locally

Use three terminals from the repository root:

```bash
make dev-ai
make dev-api
make dev-web
```

Open <http://localhost:5173>, then select **Investigate synthetic case**. The expected recommendation is `RETRY_LATER` with source `deterministic-mock`.

Optional database:

```bash
colima start
make db-up
```

## Verify

```bash
make test
make health       # services must already be running
make smoke        # AI and API must already be running
```

## One request, end to end

1. React posts the synthetic `CASE-DEMO-001` request to `POST /api/investigations/analyze` on Spring.
2. Spring validates the browser contract and maps it to `POST /v1/analyze` on FastAPI.
3. FastAPI applies a deterministic rule (`PROCESSOR_TIMEOUT` → `RETRY_LATER`) and returns evidence. It performs no model or network call.
4. Spring returns the typed response to React, which renders the recommendation, summary, and evidence.

The boundary is intentional: a future model provider can change behind FastAPI without exposing it to the UI, while Spring remains the place for payment-domain policy and authorization.

See `docs/STATUS.md` for the exact checkpoint and `docs/CONTRACTS.md` for the request/response contract.
