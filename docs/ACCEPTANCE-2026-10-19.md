# Local browser acceptance — 2026-10-19

## Scope

Completed the narrow browser checkpoint carried forward from 2026-10-18. No product code, AWS resource, model call, payment action, or credential change was made.

## Actual local evidence

1. `lsof -nP -iTCP:5173 -sTCP:LISTEN` identified PID 9087 as this repository's existing Vite process, running from `apps/web`; it was reused rather than stopped.
2. `make dev-api` started Spring locally. `curl --fail --silent http://127.0.0.1:8080/actuator/health` returned `{"status":"UP"}`.
3. At `http://localhost:5173`, the synthetic Alpha case screen loaded with five cases and the ordered timeline for CASE-001.
4. Keyword search for `arrival payment order` displayed `POL-TIMELINE@1#rule`.
5. Offline-vector search for the same query displayed `POL-MISSING@1#rule`, `POL-TIMELINE@1#rule`, and `POL-DELAY@1#rule`, each visibly labeled offline-only.
6. Keyword search for `unmatched-never-recorded-term` displayed the explicit state: “No eligible policy evidence for this query.”

## Result

The policy-evidence panel is now manually verified on its intended port, including keyword, offline-vector, and no-answer states. The offline-vector result remains a deterministic development fixture, not evidence of live semantic retrieval quality.

## Boundary

The next planned work is the separate grounded-investigation slice: pass Spring-selected deterministic facts plus retrieved policy excerpts into the review contract while preserving citations and insufficient-evidence behavior. It was not started in this checkpoint.
