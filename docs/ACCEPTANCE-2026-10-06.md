# Acceptance evidence — 2026-10-06, America/Chicago

Scope: local deterministic case browser. Single agent. Repository began clean on main at `3ba1227`. No applicable AGENTS.md found. FastAPI was not started; `lsof -nP -iTCP:8000 -sTCP:LISTEN` returned no listener. No model or external payment system was called.

## Commands and results

1. `colima start --cpu 2 --memory 4 --disk 30` — exit 0; existing VM started.
2. `docker compose up -d --wait postgres` — healthy.
3. `make db-seed` — migration V001 and synthetic-development-v1 loaded successfully.
4. `mvn -B -ntp spring-boot:run` — API started on 8080.
5. `make test` — exit 0; frontend build: 30 modules, Java: 6 passed (2 existing controller tests, 4 new rule tests), Python: 2 passed.
6. Initial `make cases-check` — seed twice/snapshots and exact row counts passed, then HTTP 500. Spring logged role paymentops does not exist. Read-only `lsof` confirmed an existing host PostgreSQL process owned IPv4/IPv6 port 5432.
7. Focused repair 1: changed Compose/default JDBC/.env.example host port to 55432. Recreated only this project's container retaining volume and restarted Spring. Existing host PostgreSQL unchanged.
8. `make cases-check` — exit 0. Actual output:

```text
Migration verified: V001__investigation_cases.sql
Fixture release verified: synthetic-development-v1
Migration verified: V001__investigation_cases.sql
Fixture release verified: synthetic-development-v1
PASS: migrations and seed run twice; complete table snapshots identical
PASS: exactly 2 tenants, 10 cases, 22 event deliveries, 6 policies
PASS: TENANT-ALPHA/CASE-001: ordered events, facts, flags, policy versions and sources
PASS: TENANT-ALPHA/CASE-002: ordered events, facts, flags, policy versions and sources
PASS: TENANT-ALPHA/CASE-003: ordered events, facts, flags, policy versions and sources
PASS: TENANT-ALPHA/CASE-004: ordered events, facts, flags, policy versions and sources
PASS: TENANT-ALPHA/CASE-005: ordered events, facts, flags, policy versions and sources
PASS: TENANT-BETA/CASE-006: ordered events, facts, flags, policy versions and sources
PASS: TENANT-BETA/CASE-007: ordered events, facts, flags, policy versions and sources
PASS: TENANT-BETA/CASE-008: ordered events, facts, flags, policy versions and sources
PASS: TENANT-BETA/CASE-009: ordered events, facts, flags, policy versions and sources
PASS: TENANT-BETA/CASE-010: ordered events, facts, flags, policy versions and sources
PASS: missing/wrong-tenant case 404; missing/blank tenant 400; unknown tenant empty; health UP
```

9. SQL version queries returned PostgreSQL `17.11 (Debian 17.11-1.pgdg12+2)` and vector `0.8.6`.
10. `git diff --check` — no whitespace errors. Filename-only credential-pattern scan excluded private data and build artifacts and returned no matches (rg exit 1 means no match). This is a limited pattern check, not a security certification. Git ignores .env, private/, .venv, node_modules and target.

## Browser observations

Opened localhost:5173 and observed five Alpha case buttons. CASE-001 showed SETTLED, 12500 USD minor units, AUTHORIZED/CAPTURED/SETTLED in order and no rule flag. Selected CASE-002: DELAYED_SETTLEMENT cited CASE-002-c and POL-DELAY@1. Selected CASE-003: DUPLICATE_EVENT cited both delivery IDs CASE-003-c and CASE-003-d; four ordered deliveries preserved the repeated provider ID. Switched the tenant selector to Beta: list changed to CASE-006 through CASE-010 and CASE-006 displayed DELAYED_SETTLEMENT plus MISSING_AUTHORIZATION, with matching policy IDs and capture evidence.

## Limits

Cleanup: Ctrl-C stopped the two application processes; `docker compose stop postgres` and `colima stop` completed successfully. The named database volume and stopped container remain available. No fixture rows were removed.

Authored development expectations were used to build and verify the implementation; they are not held-out evaluation data. Human review remains pending. User-selected tenant IDs are not access control. The earlier Python HTTP mock path was not exercised today; its existing unit tests passed. No new cloud, LLM, payment, or deployment work was started.
