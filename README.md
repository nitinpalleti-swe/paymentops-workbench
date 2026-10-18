# Payment Investigation Workbench

A local-first project for investigating **synthetic payment cases** and building a reusable AI evaluation gate. The case browser reads PostgreSQL through Spring, displays event histories, and highlights deterministic evidence gaps. It requires no LLM, FastAPI, or external system and never initiates money movement.

## Service boundaries

- `apps/web` (port `5173`) owns the operator experience. It collects a synthetic case and calls only the Spring API.
- `services/api` (port `8080`) owns business-facing contracts, validation, and orchestration. It is the trust boundary between the browser and AI service.
- `services/ai` (port `8000`) owns model-facing behavior. For now it implements a deterministic, schema-validated mock with a stable response contract.
- PostgreSQL + pgvector (host port `55432`, container port `5432`) stores cases, event deliveries, and versioned synthetic policies. The host port avoids a pre-existing local PostgreSQL server on `5432`.

## Prerequisites

- Node.js 18+ or 20+ (this repo was verified with Node `22.5.1`) and npm `10.8.2`
- Java 21 and Maven 3.6.3+ (compiled with `--release 21`; Maven `3.9.15` ran on JDK `25.0.2`)
- Python 3.9+ for the currently pinned FastAPI line (verified with Python `3.9.6`; Homebrew Python `3.12.15` is installed for the next controlled upgrade)
- Boto3 `1.42.97` for the optional Bedrock Converse adapter. This is the newest package-index release compatible with the preserved Python 3.9.6 environment; it includes the `Converse` service operation. It is installed by `make setup`.
- Docker with Compose for PostgreSQL (verified with Colima `0.10.3`, Docker CLI `29.8.2`, and Compose `5.6.0`)
- `make` and `curl`
- Python `3.12` for the standard-library migration, seed, and live acceptance scripts (`python3.12` is already installed)

Current Vite releases require newer Node patch levels, so the repo intentionally pins Vite 6, whose official compatibility guidance includes Node 18, 20, and 22. Spring Boot 3.5.16 supports Java 17–25 and Maven 3.6.3+. FastAPI is pinned to the last project-selected Python 3.9-compatible line because the current FastAPI release requires Python 3.10+.

Keep private career notes in a local `private/` directory. The directory is ignored by Git.

## First setup

```bash
cp .env.example .env
make setup
```

The `.env` copy is optional for today's path; checked-in local defaults are already safe and synthetic.

## Start the case browser

From the repository root, prepare the database:

```bash
colima start
make db-up
make db-seed
make policy-ingest
```

Then use two terminals: `make dev-api` and `make dev-web`. Open <http://localhost:5173>. Each demo tenant has five cases. Select cases to inspect ordered events, flags and policy versions. Tenant selection is not authentication; this is a local synthetic demo.

`make db-seed` applies unapplied migrations and loads `fixtures/v1/dataset.json`. Repeating it does not change existing fixture rows. Applied migration and fixture checksums are enforced; do not edit applied versions. New schema changes require a new sequential `Vnnn__*.sql` file. The fixture loader currently selects v1 explicitly; a future fixture release needs a deliberate loader update.

`make policy-ingest` then ingests the local Markdown policy sources into pgvector-backed provenance tables. The default adapter is `offline-hash-v1` with eight dimensions, selected through `POLICY_EMBEDDING_PROVIDER`, `POLICY_EMBEDDING_MODEL`, and `POLICY_EMBEDDING_DIMENSIONS` environment variables. It is deterministic test data only and does not provide semantic retrieval. For example: `POLICY_EMBEDDING_DIMENSIONS=8 make policy-ingest`. A change to dimensions for the same model version fails clearly; choose a new model version and a deliberate migration instead.

Configuration: Compose reads the root `.env`; Spring and Vite consume exported environment variables, not that file automatically. With the checked-in defaults no `.env` is required. If you override `POSTGRES_PORT`, also export a matching `DATABASE_URL` before starting Spring. Export matching `POSTGRES_USER`/`POSTGRES_PASSWORD` for Spring when customizing Compose credentials. No secrets belong in frontend variables.

To stop local work (database volume preserved):

```bash
# Ctrl-C in the API and web terminals
make db-down
colima stop
```

## Verify

```bash
make test
make cases-check  # PostgreSQL and Spring running; repeats migration/seed and checks all 10 examples
make policy-check # PostgreSQL running; re-ingests local policy sources and checks vector provenance
curl --fail http://localhost:8080/actuator/health
```

`make test` builds React and runs Java/Python unit tests without a running database or FastAPI server. `make cases-check` is the live PostgreSQL integration acceptance check; it expects only the v1 fixture release in the local development database.

## Offline policy retrieval preparation

Policy source records are separate from the case fixture seed so an existing policy version is never overwritten. One Markdown `##` section becomes one chunk; each chunk stores an immutable content hash, local source path, policy/version/section ID, effective date, and tenant scope. A cache keyed by content hash and embedding-model version avoids recomputing identical text.

pgvector permits an unbounded `vector` column for model versions with different dimensions, while this project records and verifies the dimension per cached vector. It does not create a similarity index yet because Day 8 will compare keyword and vector retrieval behind one interface. Until a provider and cost budget are selected, the only adapter is an offline deterministic fixture. Amazon Bedrock documents that Titan Text Embeddings V2 accepts 256, 512, or 1024 output dimensions through `InvokeModel`; no such model, Region, or access has been selected or called here. See [the official model documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-titan-text-embeddings-v2.html).

`GET /api/policies/search?tenantId=TENANT-ALPHA&asOf=2026-10-04&query=arrival+payment+order&strategy=keyword` returns top-k source IDs, text, provenance, and scores. `strategy=vector` uses the same response contract and the local hash-vector fixture. Before either strategy ranks, Spring filters by tenant scope, effective date, and the newest eligible policy version. A lexical-evidence gate returns no answer when the local corpus contains no matching terms; this is a conservative development guard, not semantic confidence. Run `make retrieval-check` with PostgreSQL and Spring running to print all five labeled development-query results and recall@3. The fixture's vector result missed one label, so it remains explicitly offline-only.

## One case request, end to end

React requests `GET /api/cases/CASE-003?tenantId=TENANT-ALPHA`. Spring looks up that tenant's case and orders stored deliveries by occurrence time, receipt time, then event ID. It detects two deliveries with the same provider event ID, adds a `DUPLICATE_EVENT` flag with evidence IDs and `POL-DUPLICATE@1`, and returns the policy text. React renders these facts. No model interprets them.

The dataset's payment status is a recorded fixture fact, not inferred from the last arrival. The delay rule uses the fixed `observedAt` timestamp, so examples do not change as wall-clock time advances. Duplicate delivery does not prove a duplicate charge; a missing event does not prove an operation never happened. See `fixtures/README.md` for the human review exercise and development-data limitations.

## Offline adapter review (optional)

Start `make dev-ai` as well as the database, Spring, and web services. The selected case shows **Run deterministic adapter review**. Its request starts in React but contains no browser-provided evidence: Spring reads the case data and constructs cited facts, then FastAPI validates both that request and the adapter's raw response. The UI renders `success`, `insufficient_evidence`, or `provider_error` explicitly.

The boundary is intentional: a future model provider can change behind FastAPI without exposing it to the UI, while Spring remains the place for payment-domain policy and authorization. `success` means the response was structurally valid and source-cited; it is not a claim that the investigation conclusion is factually correct. See `docs/CONTRACTS.md` for the complete schema and deadline behavior.

See `docs/STATUS.md` for the exact checkpoint and `docs/CONTRACTS.md` for the request/response contract.

## Prepared EC2 deployment baseline

`infra/compose.production.yaml` is a separate, unprovisioned single-host deployment stack. Caddy serves the built React UI and is the only container with host ports (80/443); it proxies `/api/*` internally to Spring. PostgreSQL and FastAPI have no host ports, remain on an internal Docker network, and public mode forces the deterministic mock adapter.

Before provisioning, select an AWS Region, domain, account access, and monthly budget. The exact EC2/IAM/security-group/storage/backup plan, rollback limit, and itemized assumptions are in `infra/EC2_DEPLOYMENT_PLAN.md`. Copy `infra/deploy.env.example` to ignored `infra/deploy.env` only on the future host; never place AWS keys there.

The reviewed package also includes a parameterized `infra/aws/billing-alert.json` CloudFormation template. It sends an email notification when estimated monthly charges cross the approved threshold; it is not a spending cap and requires an approved recipient plus an authenticated AWS CLI session in `us-east-1`. Run `make billing-alert-config` locally to validate its JSON without AWS access.

## Optional Bedrock smoke path

Mock mode is the default and is the only mode used by `make test`. Bedrock mode has no hardcoded model ID or credentials: it uses Boto3's standard AWS credential chain and requires a selected `BEDROCK_REGION` plus a model or inference-profile ID discovered in that Region. It bounds output to 256 tokens by default, times out, retries at most one transient failure, and records safe usage metadata in the response. Do not set AWS keys in `.env`.

See `docs/CONTRACTS.md` for the discovery commands, exact settings, and the maximum-three-request smoke procedure. Do not invoke a model until the account's access and spend approval are confirmed.
