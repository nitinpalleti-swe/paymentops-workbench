# Local recovery and rollback acceptance — 2026-11-01

- Corrected `infra/scripts/rehearse-recovery.sh` to compare the V002 table name `policy_embedding_cache` rather than the nonexistent `policy_embeddings`.
- `make recovery-rehearsal` passed. It wrote an ignored, permission-restricted synthetic logical dump, restored it into a disposable PostgreSQL container running with `--network none`, and confirmed all listed row counts plus migration checksums match. The script removed that disposable container and volume; the ignored dump remains local evidence.
- Built candidate local images `paymentops/api:local-20261101` and `paymentops/ai:local-20261101`. The `paymentops-rehearsal` Compose project exposes no host ports. Candidate API/AI and PostgreSQL became healthy.
- Ran the existing application-only rollback script against the rehearsal Compose project. API and AI were recreated on `local-20261015`; their private health checks passed. PostgreSQL remained running and was not rolled back. The rehearsal project, disposable volume/network, and a temporary empty env file were removed afterward.
- This is local synthetic recovery evidence only. It does not establish AWS snapshot recovery, HA, RPO/RTO, public deployment readiness, or cloud rollback readiness. No AWS, Bedrock, provider, real-payment, or paid call occurred.

## Remaining release gate

The held-out/adversarial release evaluation remains `PENDING` by design. The configured deterministic fixture reads `expected_facts`, so it is ineligible. Before any one-time held-out run, a human must complete factual-support and task-rubric review and approve an independent adapter/configuration that receives only case/evidence input. No held-out or adversarial fixture was submitted during this work.

## Actual commands and outcomes

```bash
make recovery-rehearsal
# PASS: isolated synthetic restore row counts and migration checksums match

# candidate local API/AI build, private rehearsal start, then app-only rollback
# PASS: API and AI recreated from local-20261101 to local-20261015
# PASS: private API and AI health checks
```
