# Project Status

Last updated: 2026-11-01 (America/Chicago)

## Purpose and safety boundary

Payment Investigation Workbench is a portfolio-grade, local-first system for investigating synthetic payment cases. The reusable AI Eval Gate will later score model behavior before promotion. This repository must never contain production payment data, secrets, or code that moves real money. Career planning and other personal notes belong outside this public project (for example, an ignored `private/` directory).

## Done today (2026-11-01) — local recovery and rollback rehearsal

- Corrected the isolated recovery script's row-count table list from the nonexistent `policy_embeddings` to migration V002's `policy_embedding_cache`. `make recovery-rehearsal` passed: a synthetic logical dump restored to a disposable `--network none` PostgreSQL container with matching row counts and migration checksums.
- Built local candidate API/AI images as `local-20261101`, started the no-host-port `paymentops-rehearsal` stack, then rolled only API and AI back to the prior `local-20261015` images. Both private health checks passed; PostgreSQL was not rolled back. The disposable containers, network, volume, and temporary env file were removed afterward. The live local PostgreSQL volume was preserved.
- Held-out/adversarial evaluation remains intentionally pending. No held-out case was sent to an adapter because the only configured fixture reads `expected_facts`; human factual-support/task-rubric review and an independently approved adapter/config are still required. No model, AWS, payment, or paid call occurred.

## Done today (2026-10-31) — authorized GitHub publication

- Created the public GitHub repository at `https://github.com/nitinpalleti-swe/paymentops-workbench`, added it as `origin`, and pushed the previously verified `main` history. The repository contains synthetic fixtures only; no secrets, AWS resources, model calls, payments, or public deployment were created.
- Deliberately withheld a `v1.0.0` tag. The held-out evaluation still lacks an independent adapter plus human factual-support/task-rubric review.
- Publication is source availability, not service readiness: there is no public demo URL, deployment, or live inference.

## Done today (2026-10-30) — publication preparation, local-ready

- Rewrote the root README into a recruiter-readable guide with the problem, local demo, architecture, quick start, measured local results, design decisions, limits, and direct links to contracts, evals, release evidence, and operations docs. Evals now document the reusable second-endpoint example and all local commands.
- Performed real local browser acceptance for synthetic CASE-003: the UI displayed `DUPLICATE_EVENT`, `POL-DUPLICATE@1`, and its duplicate provider delivery evidence. The temporary API/web verification processes were stopped; the pre-existing port 5173 listener and local database were preserved.
- Scanned the tracked tree and all reachable Git history for common credential/private-key patterns: 0 matches. Ignore checks confirmed `private/`, `infra/deploy.env`, and generated eval outputs remain excluded from Git.
- At the 2026-10-30 checkpoint, no Git remote/destination was configured. The authorized 2026-10-31 follow-up created the public GitHub repository and pushed `main`; no tag, AWS deployment, public demo, model call, or payment operation was created. See `docs/ACCEPTANCE-2026-10-30.md`.

## Today’s actual verification evidence (2026-10-30)

- `make db-seed` and `make policy-ingest` — exit 0: verified migrations, synthetic fixture release, and eight offline-hash policy sections.
- Browser at `http://localhost:5173` — CASE-003 selected and showed duplicate-delivery rule/policy/event evidence. This is local synthetic UI evidence only.
- Full reachable-history common credential-pattern scan — `0` matches; ignore policy check — pass.
- `make test`, `make evals-check`, `make eval-gate-check`, `make performance-check`, and `make release-eval-check` — exit 0. The release-evaluation check remains expected-pending rather than a quality claim. `git diff --check` — exit 0.

## Done today (2026-10-29) — held-out release preflight, pending by design

- Added release-gate v2, a provenance-only release-evaluation preflight, and a draft report. The preflight fingerprints the frozen 20 held-out and 10 adversarial synthetic cases, preserving case/source/rubric/schema references and source/config hashes without emitting expected-answer text.
- The expected `PENDING` status is a safe block, not a passing quality result: the only adapter is a deterministic fixture that derives output from `expected_facts`, and factual-support/task-rubric human reviews remain missing. The one-run held-out limit remains unused; no held-out/adversarial case was submitted to an adapter.
- `make release-eval-check` passed by verifying this expected block and the 20/10 manifests. `make evals-check` and `make test` passed. See `docs/ACCEPTANCE-2026-10-29.md` and `docs/RELEASE_EVALUATION_REPORT.md`.

## Today’s actual verification evidence (2026-10-29)

- `make release-eval-preflight` — expected exit `2`: wrote a local ignored manifest for release-gate v2 with held-out/adversarial counts, source/config hashes, and explicit blockers; it performed no evaluation call.
- `make release-eval-check` — exit 0: confirmed the expected pending block, 20 held-out records, 10 adversarial records, and a one-run limit.
- `make evals-check` — exit 0: dataset structural separation remains intact.
- `make test` — exit 0: Vite build, 10 Spring tests, and 7 FastAPI tests passed offline. `git diff --check` — exit 0.

## Done today (2026-10-28) — recovery/release freeze, blocked checkpoint

- Added a local-only isolated recovery Compose configuration (no host ports), a permission-restricted dump/restore rehearsal script, a read-only synthetic release-gate config, and `docs/RELEASE_RUNBOOK.md`. The release config freezes mock mode and records proposed rules, known limits, and pending human review; it does not claim release readiness.
- Extended application rollback tooling to accept an isolated Compose file/project and service list while preserving production defaults. It remains application-only and intentionally never reverses migrations.
- The local restore rehearsal dumped synthetic data to ignored `infra/backups/`, used a disposable no-network PostgreSQL container/volume, and never wrote to the live database volume. It then stopped at its row-count comparison due to a script/table-name mismatch: `policy_embeddings` was checked but migration V002 defines `policy_embedding_cache`.
- Two focused repairs were used (shell syntax, then explicit isolated database creation). Per the session rule, the table-name issue was preserved without a third repair/retry. Application rollback was not run after this recovery blocker. See `docs/ACCEPTANCE-2026-10-28.md`.

## Done today (2026-10-27) — mock performance baseline

- Added `make performance-check`, a mock-only 60-request, concurrency-4 Eval Gate workload with correlated retrieval/provider/tool/total timings, p50/p95, token estimates, errors, failed-attempt count, cost estimate, and quality counters.
- Compared rebuilding immutable synthetic context per request to caching it. The actual local benchmark preserved quality (`120/120` facts and retrieval recall@2) and cost ($0) while reducing total p50/p95 from `0.0379/0.0911 ms` to `0.0150/0.0217 ms` in that one mock run.
- This is explicitly not live-model latency, a capacity forecast, or an AWS cost claim. See `docs/ACCEPTANCE-2026-10-27.md`.

## Today’s actual verification evidence (2026-10-28)

- `make performance-check` — exit 0: 60 mock-only synthetic requests at concurrency 4; correlated p50/p95 report and unchanged rubric checks passed.
- `make test` — exit 0: Vite build, 10 Spring tests, and 7 FastAPI tests passed offline.
- `make eval-gate-check` — exit 0: both configured fixture endpoints passed their expected checks.
- Isolated recovery rehearsal — blocked accurately after two focused repairs; no third retry. Static Compose/shell validation and `git diff --check` passed.

## Done today (2026-10-26)

- Added the reusable, standard-library Python Eval Gate CLI. It accepts a development dataset and a versioned endpoint/adapter/pricing config, then compares rules, basic-summary, and grounded workflows using one applicable rubric.
- Each offline run emits per-case JSON plus `run.json` and a static HTML report. It records fact-match numerator/denominator, retrieval recall@k, abstention, token estimates, latency, errors, and an explicit estimated cost. Substantive claim support remains `unscored` for human review.
- Added two local `fixture://` configs. The default PaymentOps fixture has zero configured errors; the second tiny fixture deliberately returns one grounded provider error, proving config-based reuse and error counting without a second app or external endpoint.
- The CLI fails closed for held-out/adversarial, non-synthetic, or non-fixture endpoint inputs. Generated reports are ignored by Git. No AWS, Bedrock, provider, network, credentials, money-moving, or paid call occurred.
- See `docs/ACCEPTANCE-2026-10-26.md` for actual evidence.

## Today’s actual verification evidence (2026-10-26)

- `make evals-check` — exit 0: regenerated and verified the 30 development, 20 held-out, and 10 adversarial structural fixtures remain separated.
- `make eval-gate` — exit 0: evaluated 30 synthetic development cases across three workflows. Its default report recorded rules fact match `30/60`, basic-summary `60/60`, grounded `60/60`, and grounded retrieval recall@2 `60/60`; all default-workflow errors were `0` and fixture cost was `$0`.
- `make eval-gate-check` — exit 0: reran the same CLI through `fixture://second-mock-v1`; its one deliberately configured grounded provider error was preserved and counted.
- `git diff --check` — exit 0. No repair was needed.

## Done today (2026-10-25)

- Added Eval Gate v1 synthetic fixtures: 30 development, 20 frozen held-out, and 10 adversarial cases. Development and held-out scenario-family IDs are disjoint to prevent direct family leakage.
- Added a reusable JSONL schema shape, manifest, deterministic generator, and `make evals-check` validator. Required evidence IDs, facts, answerability, prohibited behavior, rubric, and review-label fields are enforced.
- `make evals-check` passed. Ambiguity and missing-evidence held-out labels remain marked for human review; no model performance claim exists. See `docs/ACCEPTANCE-2026-10-25.md`.

## Done today (2026-10-24)

- Completed the remaining Day 13 local failure boundary: Spring creates one request budget and request ID, applies remaining time to PostgreSQL retrieval with transaction-local `statement_timeout`, and constrains the FastAPI call to the remaining budget.
- Added deterministic expired-budget coverage and structured deadline/database failure responses. Existing FastAPI malformed-output, timeout, and 429 handling remains covered; no retry framework or tool framework was introduced.
- `make test` passed: React build, 10 Spring tests, and 7 FastAPI tests. See `docs/ACCEPTANCE-2026-10-24.md`.

## Done today (2026-10-23)

- Added a local-only synthetic review workflow: versioned draft note, transactional approval, and one durable audit event. The server owns the fixed demo reviewer identity; it is explicitly not authentication and cannot authorize a financial action.
- Verified stale draft rejection (HTTP 409), wrong-tenant rejection (HTTP 404), duplicate approval idempotency, and concurrent approval safety. Each approved synthetic draft produced exactly one database audit event.
- Added a small React demo-note panel and FastAPI structured 429 handling with an `X-Request-Id` response header. Existing timeout and malformed-output tests remain passing.
- The Day 13 shared total deadline across retrieval, database, and model calls remains pending; current model bounds are not represented as one cross-service budget. See `docs/ACCEPTANCE-2026-10-23.md`.

## Done today (2026-10-21)

- Completed the preserved grounded-investigation slice. Spring now turns case-linked, tenant/date/version-eligible policy sections into source-cited review facts; flags retain deterministic event citations and add the retrieved section citation when eligible.
- Added explicit no-policy-evidence behavior: Spring returns `insufficient_evidence` without calling FastAPI when events exist but no eligible policy section does. It also handles the no-event/no-policy path before request construction.
- Corrected the inherited assertion to match the intended contract: a no-policy-evidence case still retains its event-cited rule flag, so it has three deterministic facts rather than two.
- Verified the real local CASE-003 path through React → Spring → FastAPI deterministic mock. The screen displayed event facts, `POL-DUPLICATE@1#rule`, `POL-REVIEW@2#rule`, and human-review-required status. See `docs/ACCEPTANCE-2026-10-21.md`.

## Today’s actual verification evidence (2026-10-21)

- `cd services/api && mvn test` — exit 0: 9 Spring tests passed.
- `make test` — exit 0: Vite production build (29 modules), Spring 9 tests, FastAPI 6 tests passed offline.
- `make policy-check` — exit 0: eight source sections re-ingested idempotently with provenance, version, scope, and dimension safeguards.
- Local-only `POST /api/cases/CASE-003/analysis?tenantId=TENANT-ALPHA` returned `success`, `DUPLICATE_EVENT`, `required`, and `deterministic-mock`; browser verification showed the same cited facts. No paid or external call occurred.

## Done today (2026-10-19)

- Completed the deliberately paused browser checkpoint with no code change and no external call. The existing workbench Vite process was confirmed on the intended port 5173; Spring started locally and its health endpoint returned `{"status":"UP"}`.
- Manually verified the React policy-evidence panel for a keyword result, offline-vector results, and an explicit no-answer result. The results remain synthetic and the vectors remain labeled offline-only; this is not live semantic retrieval validation.
- Preserved the next grounded-investigation slice for its own scope: it must add retrieved policy excerpts to the review context while retaining deterministic facts, citations, and insufficient-evidence behavior. See `docs/ACCEPTANCE-2026-10-19.md`.

## Today’s actual verification evidence (2026-10-19)

- `lsof -nP -iTCP:5173 -sTCP:LISTEN` — confirmed the prior listener was this repository's Vite process rather than an unrelated application.
- `make dev-api`, then `curl --fail --silent http://127.0.0.1:8080/actuator/health` — Spring returned `{"status":"UP"}`.
- Browser at `http://localhost:5173` — CASE-001 loaded with its ordered timeline; keyword query `arrival payment order` returned `POL-TIMELINE@1#rule`; offline-vector search returned three visibly offline-only sources; query `unmatched-never-recorded-term` returned “No eligible policy evidence for this query.”
- No repair was needed today. The incomplete browser checkpoint from 2026-10-18 is now closed. No AWS, Bedrock, provider, money-moving, or credential action occurred.

## Done today (2026-10-18)

- Added [BUSINESS_AND_TECHNICAL_FLOW.md](BUSINESS_AND_TECHNICAL_FLOW.md), a reviewable map of the synthetic business flow, service boundaries, current local baseline, pending work, and optional AWS/GitHub decisions. It does not mark the browser verification or any AWS deployment as complete.
- Reused the clean repository and the offline `offline-hash-v1` embedding fixture. No applicable `AGENTS.md` exists; used one agent and made no external, paid, or money-moving call.
- Added one Spring policy-search contract with `keyword` and `vector` strategies returning the same source ID/text/metadata response shape. Server-side eligibility filters tenant scope, effective date, and superseded versions before ranking.
- Added five labeled synthetic development queries, including one no-answer case; added a tenant-scoped `POL-REVIEW@2` source so cross-tenant exclusion is observable. A conservative lexical-evidence gate returns no results when neither strategy has a credible local lexical candidate.
- Added a compact case-screen evidence panel that calls the selected strategy and labels vector results `offline-only`. It shows source ID, score, scope, effective date, source path, and readable section text.
- Added `make retrieval-check`, an actual local report of both strategy results and recall@3. The offline vector fixture missed the duplicate query, so it is explicitly not presented as semantic/provider retrieval quality.

## Today’s actual verification evidence (2026-10-18)

- `make policy-check` — exit 0: eight versioned source sections re-ingested idempotently; provenance and dimension mismatch checks passed.
- `make test` — exit 0: Vite production build (29 modules), Spring 8 tests, and FastAPI 6 tests passed offline.
- `make retrieval-check` — exit 0: all four answerable development labels were found by keyword search; the no-answer query returned `[]` in both modes; tenant and effective-version filters excluded Alpha-only `POL-REVIEW@2` for Beta and superseded `POL-DELAY@1` after the v2 effective date. The actual offline-vector result for the duplicate query had recall@3 `0/1`.
- Focused repair 1 corrected an over-strict development query word that did not appear in the source text. Focused repair 2 corrected SQL whitespace producing `WHEREs`. The browser check then found port 5173 already occupied; the new dev server used 5174 and was blocked by the intentional 5173-only CORS policy. Per the two-repair limit, no CORS/process repair was attempted. See `docs/ACCEPTANCE-2026-10-18.md`.

## Done today (2026-10-17)

- Reused the clean repository and pgvector setup. No applicable `AGENTS.md` exists; used one agent and made no external, paid, or money-moving call.
- Added migration `V002__policy_retrieval_sources.sql` with source-release, immutable policy-section provenance, and content-hash/model-version embedding cache tables. Each stored vector has a recorded and database-checked dimension.
- Added six local Markdown policy sources for the existing logical policy IDs and a separate `POL-DELAY@2` revision to demonstrate versioned ingestion without overwriting `POL-DELAY@1` or changing current case rules.
- Added `make policy-ingest` and `make policy-check`. The only enabled adapter is deterministic `offline-hash-v1`, configured by environment model/dimension values; unapproved providers fail closed. No S3 bucket is configured, so local fixtures remain the source-file store.
- Confirmed official Bedrock documentation for Titan Text Embeddings V2's configurable 256/512/1024 dimensions through `InvokeModel`, but did not select a model, Region, credentials, or call budget.

## Today’s actual verification evidence (2026-10-17)

- `make policy-check` — exit 0 after migration: re-ingested six v1 plus one v2 source section without duplicates; confirmed every vector joins to nonempty source text/path, `POL-DELAY@2` is distinct, and a same-model dimension change fails clearly.
- `make test` — exit 0: Vite production build (29 modules), Spring 7 tests, and FastAPI 6 tests passed offline.
- Two focused repairs were required: tuple-only psql output for scalar cache checks, then a generalized checksum guard to support the policy release's `release_id` key. The final focused rerun passed.
- No AWS CLI/session, S3 bucket, selected embedding model/Region, or approved embedding budget exists. The real provider path remains unverified; zero external calls were made. See `docs/ACCEPTANCE-2026-10-17.md`.

## Done today (2026-10-16)

- Re-read the recorded EC2 plan and reused the clean deployment baseline. No applicable `AGENTS.md` exists; used one agent and made no AWS API call or cloud change.
- Added a parameterized CloudFormation billing-alert template: one SNS email subscription plus one `AWS/Billing` `EstimatedCharges` CloudWatch alarm. It contains no email, account ID, or credential, is designed to be deployed in `us-east-1`, and the recipient must confirm the subscription after an account Billing principal enables CloudWatch billing alerts.
- Added `make billing-alert-config` for local JSON validation and documented the exact future authenticated deployment command. The alarm is explicitly documented as an estimate/notification, not a hard spending cap.
- Kept the public Compose baseline mock-only. Caddy remains the only public service; Spring, FastAPI, and PostgreSQL declare no host ports and use the private Docker network.

## Today’s actual verification evidence (2026-10-16)

- `make billing-alert-config` — exit 0; the checked-in CloudFormation JSON parsed locally.
- Production Compose `config -q` — exit 0 with placeholder domain/database values; local static check confirmed mock-only adapter mode and no host ports for API, AI, or PostgreSQL.
- `make test` — exit 0: Vite production build (29 modules), Spring 7 tests, and FastAPI 6 tests passed offline.
- `git diff --check` — exit 0.
- AWS CLI is not installed. No approved AWS account session, Region, domain/DNS control, monthly cap, billing-alert recipient, or authority to create resources is recorded. Accordingly no external URL, DNS, TLS certificate, health/case endpoint, private-port probe, billing alert, CloudWatch log, deployed image/commit, or Bedrock request was attempted. See `docs/ACCEPTANCE-2026-10-16.md`.

## Done today (2026-10-15)

- Reused the clean repository and its local Compose setup. No applicable `AGENTS.md` file exists; used one agent and did not provision cloud resources.
- Added a separate production Compose configuration for one EC2 host: Caddy is the only public 80/443 container, while Spring, FastAPI, and PostgreSQL have no host ports and run on a private Docker network.
- Added version-tagged Docker builds for web/Caddy, Spring, and FastAPI; public Compose hard-codes mock adapter mode so public requests cannot create paid Bedrock traffic.
- Added deployment, HTTPS smoke, PostgreSQL logical backup, and application-only rollback scripts. Rollback intentionally cannot reverse database migrations; recovery requires a human-reviewed dump/snapshot restore.
- Added an exact EC2/IAM/security-group/persistence/backup plan with an estimated `~$32.61/month` single-host `us-east-1` baseline, excluding transfer/domain/support and model spend. Model selection and Bedrock access remain absent.
- Used official AWS pricing sources for gp3 storage, public IPv4, CloudWatch logs, EBS snapshot storage, and illustrative Nova Lite token pricing. The chosen Region is a planning assumption only.

## Today’s actual verification evidence (2026-10-15)

- Production Compose passed `config -q` using placeholder local values.
- Built `paymentops/web:local-20261015`, `paymentops/api:local-20261015`, and `paymentops/ai:local-20261015` successfully on the local ARM64 Docker runtime.
- Caddy accepted the HTTPS/reverse-proxy configuration with a placeholder domain. No domain/DNS or live public endpoint was tested.
- AWS resources, IAM changes, backups, logs, model calls, and paid requests: zero. See `docs/ACCEPTANCE-2026-10-15.md`.

## Done today (2026-10-14)

- Reused the clean repository and used one agent. Read the current AWS documentation for model/inference-profile discovery and the Bedrock Runtime `Converse` API before implementation.
- Added optional `BedrockConverseAdapter` behind `PAYMENTOPS_ADAPTER_MODE=bedrock`; mock mode remains the default and no AWS call occurs unless both a selected Region and a discovered model/profile ID are supplied through environment configuration.
- Used Boto3's standard credential chain only. Added one system instruction and one JSON synthetic-facts message, `temperature: 0`, a bounded `maxTokens` output (default 256, max 1024), SDK retries disabled, an 8-second SDK timeout, outer 9-second service deadline, and at most one explicit retry for named transient errors.
- Added safe `model_run` response metadata for real calls: provider, model/profile ID, Region, prompt version, output bound, input/output/total tokens, measured latency, and retry count. Credentials and prompt bodies are never logged or persisted.
- Added offline fake-client coverage for Converse payload shape, token accounting, and exactly one transient retry. Existing malformed-output, unknown-source, and simulated-timeout tests remain in place.
- Installed Boto3 `1.42.97`, the newest package-index release compatible with the intentionally preserved Python `3.9.6` environment. Verified its Botocore service model includes `Converse`.
- Documented AWS discovery/configuration, operational bounds, tokens/context/variability, and why mock tests do not establish model quality in `README.md` and `docs/CONTRACTS.md`.

## Today’s actual verification evidence (2026-10-14)

- `make test` — exit 0: Vite production build (29 modules), Spring 7 tests, and FastAPI 6 tests passed offline.
- Boto3 `1.42.97` installed into `.venv`; local service-model check confirmed `Converse` is available. No AWS SDK client was constructed with credentials during offline tests.
- Standard SDK configuration check returned `UNCONFIGURED` for the default Region. AWS CLI is not installed. Consequently model/profile discovery and live Bedrock smoke requests are unverified, and zero live requests were made.
- Repair 1: current Boto3 `1.43.x` requires Python 3.10+, so installation under the preserved Python 3.9.6 environment failed. Pinned `1.42.97` after confirming it supports Converse. No further repair loop was needed.

## Done today (2026-10-13)

- Reused the clean existing repository and its deterministic case/timeline path. No applicable `AGENTS.md` file was present; used one agent and made no cloud, Bedrock, paid-model, or money-moving call.
- Added a small Python `ModelAdapter` interface and offline `DeterministicMockAdapter`. FastAPI now owns Pydantic request/response schemas with `case_id`, `issue_category`, source-cited `facts`, `missing_info`, `next_step`, `review_status`, and the explicit `success`, `insufficient_evidence`, and `provider_error` states.
- Rejected unknown source IDs on requests and malformed or unknown-citation adapter output before it can be shown as success. Adapter failures and deadlines become structured `provider_error` responses.
- Added FastAPI's bounded async adapter call (250 ms local default) and Spring's configurable HTTP connect/read deadline (`AI_DEADLINE_MS`, default 750 ms). Both retain the case in human review on failure.
- Connected the existing case screen to `POST /api/cases/{caseId}/analysis?tenantId=...`. Spring derives the adapter request from tenant-scoped stored case facts, deterministic timeline, rule flags, and policy versions; it does not trust UI evidence.
- Updated the UI to show state, next step, missing information, source-cited facts, and structured errors rather than fabricated success. The timeline remains deterministic and independently visible.
- Updated `docs/CONTRACTS.md` and `README.md` with exact schema, boundary responsibilities, deadlines, async-versus-blocking explanation, and the distinction between schema validity and factual correctness.
- First focused repair: the preserved Python 3.9.6 environment rejected `X | None` annotations. Replaced them with `Optional[...]`; this is compatible with the deliberately pinned local FastAPI checkpoint.

## Today’s actual verification evidence (2026-10-13)

- `make test` — exit 0 after the one focused Python 3.9 compatibility repair: Vite production build (29 modules), Spring 7 tests, and FastAPI 5 tests passed offline.
- FastAPI tests cover valid deterministic output, malformed adapter output, unknown input source ID (`422`), and a simulated adapter timeout. Java test covers construction of source-cited request facts from deterministic data.
- `git diff --check` — exit 0 before final documentation edits; final repository check follows this update.
- Live local acceptance passed: FastAPI and Spring health endpoints were UP; `CASE-003` returned source-cited `success`; `CASE-008` returned source-cited `insufficient_evidence` and its missing event timeline. Browser observation confirmed both states are rendered explicitly. See `docs/ACCEPTANCE-2026-10-13.md` for exact commands and observed output.

## Done today (2026-10-06)

- Reused the existing repository, with clean starting Git state and no applicable AGENTS.md files. Used one agent.
- Added versioned synthetic development fixtures: 10 cases, 22 event deliveries, 2 tenants, 6 short policies with IDs/versions/effective dates, and authored expected facts/source IDs. These are NOT held-out evaluation data.
- Added transactional SQL migration V001 and checksum-protected, idempotent fixture loading using Python standard library and Compose psql. No new ORM or migration framework.
- Added Spring JDBC case-list/detail APIs with tenant-scoped queries, deterministic timeline ordering, rule flags, cited event IDs and versioned policy text.
- Updated the existing React screen with case/tenant selection, recorded facts, flags, timelines and policies. Preserved the optional earlier Python mock demo.
- Resolved a local PostgreSQL port collision by moving this project's host port to 55432; retained the existing server on 5432. API and database bind to loopback.
- Passed live acceptance and UI checks without FastAPI, an LLM, Bedrock, or external systems.
- After verification, stopped the API, web server, project database container and Colima; named database volume retained for restart.

## Versions selected

- React `19.3.0`, React DOM `19.3.0`
- Vite `6.4.3`, `@vitejs/plugin-react` `4.3.4` (Vite 6 supports the installed Node 22.5.1; 6.4.3 includes fixes for advisories affecting 6.4.1)
- Spring Boot `3.5.16`, Java release `21`
- Spring JDBC `6.2.19`, PostgreSQL JDBC `42.7.11` (managed by the existing Spring Boot parent)
- FastAPI `0.115.12`, Uvicorn `0.34.2`, Pydantic `2.11.5`, pytest `8.3.5`, HTTPX `0.28.1`
- PostgreSQL 17 + pgvector image `pgvector/pgvector:0.8.6-pg17-bookworm`
- Running database verified as PostgreSQL `17.11`, pgvector `0.8.6`; new scripts use Python `3.12.15` without third-party dependencies.

Selection notes: Spring's official 3.5 system requirements confirm Java 17–25 and Maven 3.6.3+. Vite 6 official docs support Node 18, 20, and 22. The current FastAPI release requires Python 3.10+, so the AI service is intentionally pinned to a Python 3.9-compatible release for this machine's Python 3.9.6. pgvector's official image publishes the pinned PostgreSQL 17 tag.

## Today's actual verification evidence

Full command results and observed UI evidence: `docs/ACCEPTANCE-2026-10-06.md`.

- `make test` — exit 0: React build (30 modules), 6 Java tests, 2 Python tests passed.
- `make cases-check` — exit 0 after one focused repair: migration/seed twice with identical complete table snapshots; exact counts 2/10/22/6; all 10 cases' facts/flags/source IDs/order; wrong-tenant/missing 404; missing/blank tenant 400; unknown tenant empty; Spring health UP.
- Browser — CASE-001, CASE-002, CASE-003 visibly showed the correct distinct timelines and flags; tenant switch to Beta showed CASE-006 with both expected flags.
- `git diff --check` passed; filenames-only credential-pattern scan had no matches; `.env`, `private/`, dependencies and build outputs remain ignored.
- First live run failed with HTTP 500 because localhost:5432 was an existing PostgreSQL instance without the paymentops role. Repair attempt 1 changed this project's default port to 55432; rerun passed. No second repair loop needed.

## Previous checkpoint evidence (2026-10-04)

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
- Human domain review of invented policies, scenario realism and authored expected facts is pending. Passing these known examples does not establish model quality or payment correctness.
- Tenant IDs scope reads but are caller-controlled, not authenticated authorization. No production multi-tenant claim, pagination, provider ingestion, or live payment operations.
- The v1 seed loader is explicitly scoped to this release. A later fixture version and changes to policy semantics need a deliberate loader/rule update; never edit an applied version.
- Maven is currently running on JDK `25.0.2` while the project compiles for Java 21. This is supported by Spring Boot 3.5.16, but setting `JAVA_HOME` to a Java 21 JDK would align build and target runtimes.
- The existing `.venv` remains on Python `3.9.6` to preserve the tested checkpoint. Python `3.12.15` is installed but migration and dependency upgrades have not been started.
- Bedrock live verification is blocked by missing selected Region, model/inference-profile ID, and explicit spend approval for up to three synthetic smoke calls. The adapter and offline test path are ready; no credentials, model IDs, or results are stored in Git.
- Deployment remains unprovisioned pending an approved Region, domain/DNS, AWS account access, explicit monthly budget, and permission to create EC2/EBS/public IPv4/IAM/security group/backup/logging resources. The public deployment must remain mock-only until authentication is added.
- AWS billing-alert deployment also needs an approved notification email, an account Billing principal to enable **Receive CloudWatch Billing Alerts** (allow about 15 minutes for the metric), and permission to create the SNS topic/subscription and CloudWatch alarm in `us-east-1`. An alarm cannot enforce a spending cap.
- Policy retrieval has source provenance, keyword/vector API paths, and a manually verified UI evidence panel. Offline hash vectors remain development fixtures, not semantic embeddings or a retrieval-quality claim. Human review of source semantics remains required.
- Eval Gate reports currently establish offline fixture behavior only. Before a paid adapter is evaluated, a human must review the expected-fact/policy labels and approve the selected model, endpoint, Region, budget, and price assumptions. Held-out and adversarial sets must remain isolated from development work.
- Held-out release evaluation is intentionally pending, not failed quality: its deterministic fixture adapter uses expected labels and is ineligible. Before a one-time run, obtain human factual-support and task-rubric review, then introduce an independently approved adapter that receives case input/evidence only. Do not tune on, run, or expose held-out/adversarial expected labels in the meantime.
- The source repository is public at `https://github.com/nitinpalleti-swe/paymentops-workbench`. `main` was pushed on 2026-10-31 after the recorded publication checks. No `v1.0.0` tag is authorized because the recovery rehearsal and independent held-out evaluation gates remain unresolved.
- Local logical restore and isolated application-only rollback rehearsals passed on 2026-11-01. Do not call backups, restore, restart behavior, or rollback AWS-verified: the result does not cover AWS/EBS snapshots, availability, recovery objectives, or cloud permissions.

## Exact commands

```bash
colima start
make db-up
make db-seed
# terminal 1
make dev-api
# terminal 2
make dev-web
# terminal 3
make test
make cases-check
# stop API/web with Ctrl-C, then preserve volume while stopping database
make db-down
colima stop
```

## Next action (next session, not today)

Next session: request human factual-support/task-rubric review before any held-out run and introduce an independently approved adapter that receives case/evidence input only, with frozen model/config/prompt/cost bounds. Preserve held-out/adversarial isolation. Do not begin public deployment or Bedrock without separately recorded Region/domain/budget/access approvals. Do not create `v1.0.0` until the independent evaluation gate passes. Stop here for today's scope.
