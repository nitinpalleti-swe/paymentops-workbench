# Synthetic development fixtures

`v1/dataset.json` contains 2 tenants, 10 cases, 22 event deliveries and 6 short policy documents. Every policy has an ID, version and effective date. These are invented development examples, **not held-out evaluation data**. Expected facts are authored in `v1/expected-facts.json` and consumed by the live acceptance check. They have not yet been independently reviewed by a human.

| Case | Tenant | Scenario / expected flags |
| --- | --- | --- |
| CASE-001 | ALPHA | Timely settlement; no flag |
| CASE-002 | ALPHA | Capture older than 24h; DELAYED_SETTLEMENT |
| CASE-003 | ALPHA | Duplicate delivery; DUPLICATE_EVENT |
| CASE-004 | ALPHA | Reversal after capture; REVERSAL_RECORDED |
| CASE-005 | ALPHA | Settlement without capture; MISSING_CAPTURE |
| CASE-006 | BETA | Capture without authorization; DELAYED_SETTLEMENT, MISSING_AUTHORIZATION |
| CASE-007 | BETA | Arrivals out of occurrence order; ordered timeline, no flag |
| CASE-008 | BETA | Empty timeline; NO_EVENTS |
| CASE-009 | BETA | Reversal without capture; REVERSAL_RECORDED, MISSING_CAPTURE |
| CASE-010 | BETA | Capture exactly 24h old; no delay flag |

Full tenant IDs are `TENANT-ALPHA` and `TENANT-BETA`. Policies are global synthetic documents, while cases and events use composite tenant/case keys. Relevant policies are explicitly associated with each case, version-pinned, and filtered by effective date at observation time. Rule implementation v1 explicitly cites policy version 1; changing policy semantics requires reviewing both code and fixtures.

Versioning: dataset release `synthetic-development-v1` is checksum-protected after loading. Event delivery IDs are distinct from provider event IDs: two deliveries can legitimately reference the same provider event. Seeding never deduplicates away that evidence. Seed writes and the release marker commit atomically under a database lock; repeat seeding is a no-op. An edited applied release fails instead of silently rewriting stored evidence. Seed does not repair out-of-band database edits; the acceptance check detects divergence.

## Policy retrieval sources

`policies/v1/` contains the same six logical synthetic policies as source-controlled Markdown with minimal metadata and one `## Rule` section each. `policies/v2/` adds a deliberate `POL-DELAY@2` revision so ingestion can prove that a changed document becomes a new policy version rather than overwriting `POL-DELAY@1`. The revision is not connected to existing case rules; it is retrieval-development data only.

`make policy-ingest` stores source release, policy/version/section ID, effective date, tenant scope, local source path, content hash, chunk text, model version, dimensions, and an embedding cache entry. The default `offline-hash-v1` vectors are deterministic fixtures, not semantic or provider-generated embeddings. `make policy-check` re-ingests both releases, proves seven source sections with provenance, and confirms that a changed configured dimension fails instead of mixing incompatible vectors.

There is no configured S3 bucket, AWS Region, selected embedding model, or approved embedding spend. Therefore local fixtures are the source-file store and no provider call occurs. A future provider adapter must use a deliberately selected model/version and its supported dimensions, preserve the content-hash cache boundary, and create a new model version instead of changing an existing vector configuration.

Deterministic facts include amount, recorded status, timestamps, order and whether expected event types are present. Flags are deterministic inferences under invented policies, not universal payment truths. A future AI interpretation could explain likely causes, but must cite source IDs and distinguish uncertainty from facts. Relevant source IDs here are curated references, not retrieval quality scores.

Human review is necessary because event names, settlement windows, reversal semantics and missing evidence depend on the payment rail and provider. These examples cover a tiny, hand-designed space and can encode the same mistaken assumptions as the code. Do not reuse these known examples as held-out tests or claim production accuracy from their passing results.

Learning exercise: inspect CASE-003's two capture deliveries. Identify which IDs repeat, which timestamps differ, and why those facts cannot prove two charges. Then review whether POL-DUPLICATE's wording supports the flag without asserting a financial outcome. Record suggested changes separately before creating a new fixture version.
