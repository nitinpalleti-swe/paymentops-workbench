# Mock performance acceptance — 2026-10-27

- Added `make performance-check`, a controlled offline workload of 60 synthetic development requests at concurrency 4. It measures correlated local retrieval, mock-provider, scoring-tool, and total wall-clock timings; records tokens, estimated cost, errors, and quality separately for each sample.
- Compared a baseline that rebuilds immutable synthetic context on every request with an in-process immutable-context cache. The rubric, facts, source IDs, dataset, mock adapter, and token totals were unchanged: fact match `120/120`, retrieval recall@2 `120/120`, manual claim support `unscored`, 0 errors, 7,630 input/956 output estimated tokens, and $0 fixture cost for both variants.
- Actual one-run mock measurements: baseline total p50/p95 `0.0379/0.0911 ms`; cached total p50/p95 `0.0150/0.0217 ms`. Baseline retrieval p50/p95 was `0.0174/0.0423 ms`; cached retrieval was `0.0002/0.0005 ms`.
- This is a local mock-only micro-workload, not provider latency, production capacity, or a dollar-savings claim. No model/provider request occurred; failed attempts are recorded as `0` in this run rather than omitted.
- `make performance-check`, `make test`, `make eval-gate-check`, and `git diff --check` passed.

Learning note: p95 describes the slow end of this small sample, not the average. Concurrency can make independent requests contend for CPU or a shared dependency. A cache is valid only while its key includes every input that affects the answer; cached immutable synthetic context did not change the evaluation rubric or expected evidence here.
