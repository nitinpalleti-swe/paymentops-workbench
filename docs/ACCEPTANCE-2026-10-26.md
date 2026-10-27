# Reusable Eval Gate acceptance — 2026-10-26

- Added an offline Python CLI that evaluates **only** the 30 synthetic development records. It rejects empty, non-development, non-synthetic, and non-fixture-endpoint inputs.
- The same applicable rubric compares three intentionally simple workflows: `rules`, `basic_summary`, and `grounded`. Each run writes per-case JSON, `run.json`, and a static HTML report.
- Reports preserve numerator/denominator values for fact matching, retrieval recall@2, abstention, tokens, latency, errors, estimated cost, and the explicit manual `unscored` claim-support field.
- `make eval-gate` passed for `fixture://paymentops-mock-v1`. The deterministic report recorded: rules facts `30/60`, basic-summary facts `60/60`, grounded facts `60/60`; only grounded retrieved cited evidence (`60/60` recall@2). All three had correct abstention `30/30`, zero errors, and $0 fixture pricing.
- `make eval-gate-check` passed: it ran the same development dataset against the default fixture and `fixture://second-mock-v1`; the configured second endpoint recorded one grounded `provider_error`. This demonstrates configuration-based reuse and error accounting without a new app or a paid call.
- `make evals-check` and `git diff --check` passed. No provider, network, AWS, credential, or payment operation occurred.

This is an offline fixture report, not an AI-quality claim. Exact-match metrics test the fixture behavior; human reviewers must score substantive claim support before any promotion decision.
