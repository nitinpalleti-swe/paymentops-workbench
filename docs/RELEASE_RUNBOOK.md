# Read-only synthetic demo release runbook

## Frozen scope

The release candidate is the local, synthetic-only Payment Investigation Workbench with mock AI mode. Its current release-evaluation configuration is `infra/release/release-gate-v2.json`; it contains no secret, account, Region, model ID, or AWS permission. Capture the release commit with `git rev-parse HEAD` immediately before a release review. Do not deploy an uncommitted working tree.

The public/demo posture remains read-only: no real payment data, payment movement, provider ingestion, anonymous live inference, or authorization claim. Caddy is the only intended public service in the prepared deployment package; database, Spring, and AI ports remain private.

## Recovery rehearsal (local only)

Run `make recovery-rehearsal` while the local Compose database is healthy. It writes a permission-restricted logical dump under ignored `infra/backups/`, restores it into a disposable `--network none` PostgreSQL container with a disposable volume, then compares row counts and migration checksums. It cannot overwrite the live Compose database volume. The container and its volume are removed automatically; the ignored dump is retained as local rehearsal evidence.

This proves only a local logical restore at one point in time. It is not an AWS/EBS snapshot restore, HA test, or recovery-point/recovery-time guarantee.

The scripted logical restore and isolated application rollback rehearsal passed once on 2026-11-01 using synthetic data. Repeat the rehearsal after any migration, backup-tooling, or image-build change; one local result does not establish cloud recovery readiness.

## Isolated application rollback rehearsal

`infra/compose.rehearsal.yaml` has no host ports and uses a separate project/volume. First tag the prior verified local images and build the candidate image tags. Start the rehearsal project, verify AI and API health from inside the private network, then invoke `rollback-app.sh` with `COMPOSE_FILE=infra/compose.rehearsal.yaml`, `COMPOSE_PROJECT_NAME=paymentops-rehearsal`, and `ROLLBACK_SERVICES='api ai'`. Confirm the two app services restart on the prior tag; PostgreSQL is intentionally not changed.

Application rollback never reverses a migration. Restore a database only from a reviewed dump or snapshot decision. If a later schema migration is not backward-compatible with the prior app image, block the release instead of attempting an unsafe rollback.

## Release gate

The proposed thresholds are in the release config: all access/approval checks pass, no fabricated source ID in checked cases, and at least 24 of 30 development cases have human review under the agreed rubric. Human claim support, latency, and cost targets are intentionally pending; their absence means **not release-ready**, not “passing by default.” Keep held-out and adversarial fixtures out of development tuning. The current mock adapter is not eligible for the held-out suite because it derives output from `expected_facts`; run `make release-eval-preflight` to preserve a provenance manifest and verify that block before any independent adapter is approved.

## AWS boundary

No AWS deployment is authorized by this runbook. A future deployment needs the separately approved Region, domain/DNS control, account session, budget, billing-alert recipient, and resource-creation authority. It must remain mock-only until authentication and any paid-model approval are separately completed.
