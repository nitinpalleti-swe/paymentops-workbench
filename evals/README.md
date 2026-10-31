# Evals

This directory contains the reusable, local-first AI Eval Gate. The seed dataset contains only synthetic cases and mirrors the deterministic mock so the contract is reviewable before any model is introduced.

## Reuse example

The same CLI accepts a versioned adapter config, so a second endpoint fixture is evaluated without copying an application:

```bash
make eval-gate-check
```

It runs the 30 development records against `fixture://paymentops-mock-v1` and `fixture://second-mock-v1`; the second fixture deliberately records one provider error to prove that reports count failures instead of hiding them. This is a reusable contract demonstration, not a model-quality claim.

Run `make eval-gate` to evaluate only `development-v1.jsonl` using the default fixture endpoint. It writes per-case JSON for the rules, basic-summary, and grounded workflows, along with `run.json` and a static `report.html` beneath the ignored `evals/out/` directory. Run `make eval-gate-check` to prove the same CLI works with a second configured endpoint fixture and counts its deliberately configured error.

Each endpoint configuration is versioned and includes its adapter version plus explicit token-price assumptions. Fixture token counts are deterministic local estimates, not provider usage. A future paid adapter must report actual usage separately and must be explicitly approved. Claim support is deliberately `unscored`: a human reviews whether an output's substantive claims are actually justified. The CLI rejects held-out/adversarial data, non-synthetic rows, and non-fixture endpoints.

`make release-eval-preflight` is intentionally different: it validates and fingerprints the frozen held-out/adversarial inputs, then returns status `PENDING` until an independent adapter and human factual-support/task-rubric review exist. It must not run the deterministic fixture against held-out records because that fixture constructs output from `expected_facts`.

## Useful commands

```bash
make evals-check              # fixture schema/count/split validation
make eval-gate                # development-only report
make eval-gate-check          # reusable second fixture endpoint
make performance-check        # 60-request mock-only timing sample
make release-eval-check       # proves unsafe held-out execution is blocked
```
