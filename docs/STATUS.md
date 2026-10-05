# Project Status

Last updated: 2026-10-04 (America/Chicago)

## Purpose and safety boundary

Payment Investigation Workbench is a portfolio-grade, local-first system for investigating synthetic payment cases. The reusable AI Eval Gate will later score model behavior before promotion. This repository must never contain production payment data, secrets, or code that moves real money. Career planning and other personal notes belong outside this public project (for example, an ignored `private/` directory).

## Done today

- Created the empty repository scaffold: React UI, Spring business API, FastAPI AI service, pgvector Compose, `evals`, `infra`, docs, and scripts.
- Wired one synthetic request React → Spring → deterministic Python mock. No paid or external AI calls exist.
- Added Spring and FastAPI health endpoints, contract validation, service tests, a live smoke script, `.env.example`, `.gitignore`, and Make targets.
- Pinned project versions and documented the service contracts and exact startup path.

## Versions selected

- React `19.3.0`, React DOM `19.3.0`
- Vite `6.4.3`, `@vitejs/plugin-react` `4.3.4` (Vite 6 supports the installed Node 22.5.1; 6.4.3 includes fixes for advisories affecting 6.4.1)
- Spring Boot `3.5.16`, Java release `21`
- FastAPI `0.115.12`, Uvicorn `0.34.2`, Pydantic `2.11.5`, pytest `8.3.5`, HTTPX `0.28.1`
- PostgreSQL 17 + pgvector image `pgvector/pgvector:0.8.6-pg17-bookworm`

Selection notes: Spring's official 3.5 system requirements confirm Java 17–25 and Maven 3.6.3+. Vite 6 official docs support Node 18, 20, and 22. The current FastAPI release requires Python 3.10+, so the AI service is intentionally pinned to a Python 3.9-compatible release for this machine's Python 3.9.6. pgvector's official image publishes the pinned PostgreSQL 17 tag.

## Actual verification evidence

- `make setup` — exit `0`; created `.venv`, installed pinned Python packages, and generated `apps/web/package-lock.json`.
- `npm audit --json` after updating Vite from vulnerable `6.4.1` to `6.4.3` — exit `0`; `0` vulnerabilities.
- `make test` (final post-fix run) — exit `0`: Vite production build succeeded (`29` modules); Spring `2/2` tests passed; FastAPI `2/2` tests passed.
- `make health` with services running — exit `0`: AI returned `{"status":"UP","service":"ai"}`; Spring returned `{"status":"UP"}`.
- `make smoke` — exit `0`: `PASS: Spring returned the deterministic Python recommendation.`
- Browser acceptance — clicked **Investigate synthetic case** at `http://localhost:5173`; the visible UI rendered `DETERMINISTIC-MOCK`, `RETRY_LATER`, the expected summary, and both evidence values.
- Local prerequisites installed through Homebrew: unified IntelliJ IDEA `2026.2.3`, Colima `0.10.3`, Docker CLI `29.8.2`, Docker Compose `5.6.0`, and Python `3.12.15`.
- `colima start --cpu 2 --memory 4 --disk 30` — Docker context `colima` started successfully using macOS Virtualization Framework.
- `make db-up` and `docker compose ps` — PostgreSQL 17 container reached `healthy` on port `5432`.
- `SELECT extversion FROM pg_extension WHERE extname = 'vector'` — returned `0.8.6`.

Repairs made during verification:

- Corrected the Python test working directory after the first collection attempt could not import `app`.
- Made `scripts/smoke.sh` executable.
- Forced Spring's AI `RestClient` to use its HTTP/1.1 request factory after Uvicorn rejected the default client's upgrade request and returned `422` for an empty body.

## Pending / blockers

- No local prerequisite blocker remains. PostgreSQL/pgvector startup has been verified.
- Bedrock is intentionally not configured or called. AWS access and spend approval are not prerequisites for today's deterministic slice.
- PostgreSQL is not yet wired to Spring; Compose establishes the reproducible local data service only.
- Maven is currently running on JDK `25.0.2` while the project compiles for Java 21. This is supported by Spring Boot 3.5.16, but setting `JAVA_HOME` to a Java 21 JDK would align build and target runtimes.
- The existing `.venv` remains on Python `3.9.6` to preserve the tested checkpoint. Python `3.12.15` is installed but migration and dependency upgrades have not been started.

## Exact commands

```bash
make setup
make test
# terminals 1–3
make dev-ai
make dev-api
make dev-web
# terminal 4
make health
make smoke
```

## Next action (next session, not today)

Recreate the AI virtual environment with Python 3.12, update its pinned dependencies in one controlled change, and rerun `make test` plus `make smoke`. Then add a first persisted synthetic investigation with a repository-level PostgreSQL integration test. Do not begin Bedrock integration until the deterministic eval contract and explicit AWS budget/access decision are in place.
