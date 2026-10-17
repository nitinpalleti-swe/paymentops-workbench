# Policy-source ingestion checkpoint — 2026-10-17

Status: **completed locally with deterministic vectors only.** No AWS, S3, Bedrock, external embedding provider, payment system, or paid request was contacted.

## Actual checks

```text
$ make policy-check
Migration verified: V001__investigation_cases.sql
Migration verified: V002__policy_retrieval_sources.sql
Policy source release verified: policy-sources-v1; sections=6; model=offline-hash-v1; dimensions=8
Policy source release verified: policy-sources-v2; sections=1; model=offline-hash-v1; dimensions=8
PASS: policy releases re-ingest idempotently; seven source sections retain provenance; POL-DELAY@2 is separate; dimension mismatch fails clearly
```

```text
$ make test
Vite production build: 29 modules
Spring: 7 tests passed
FastAPI: 6 tests passed
exit 0
```

`policy-sources-v1` contains six original local Markdown policy documents. `policy-sources-v2` contains a deliberately changed `POL-DELAY@2` source, which remains separate from `POL-DELAY@1`. The acceptance query verified that each of the seven chunks has nonempty source text/path and an embedding cache vector whose actual dimension matches the recorded dimension. Re-running both releases preserved the identical stored section snapshot.

## Provider checkpoint

The adapter accepts provider, model version, and dimension from environment configuration, but only `POLICY_EMBEDDING_PROVIDER=offline` is enabled. The deterministic `offline-hash-v1` fixture is not a semantic embedding and cannot establish retrieval quality. Official Amazon Bedrock documentation confirms that Titan Text Embeddings V2 supports configurable 256, 512, and 1024 dimensions through `InvokeModel`, but this account has no selected Region, configured model access, or approved embedding-call budget. No live provider path was attempted.

## Repairs

1. The new cache lookup initially read psql table headers as values. Added tuple-only output for scalar queries.
2. The existing checksum guard assumed every release table used a `version` key. Generalized it with an explicit key-column parameter so case fixtures retain `version` and policy sources use `release_id`.
