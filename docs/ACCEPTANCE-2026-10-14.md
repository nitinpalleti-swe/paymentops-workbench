# Acceptance evidence — 2026-10-14

The optional Bedrock path was prepared without a Bedrock invocation. All test data is synthetic; no credential, secret, or prompt body is saved here.

## Official implementation basis

- AWS recommends using the Bedrock control-plane `ListFoundationModels` and `ListInferenceProfiles` operations to discover available model IDs/inference-profile IDs for `bedrock-runtime`.
- Bedrock Runtime `Converse` accepts `modelId`, messages, system instructions, and inference configuration through a consistent cross-model interface.

## Offline verification

```text
$ .venv/bin/python -c "import botocore.session; print('Converse' in ...operation_names)"
True

$ make test
Vite production build: 29 modules
Spring tests: 7 passed
FastAPI tests: 6 passed
```

The new FastAPI test uses a fake Bedrock client. It proves the adapter sends a discovered ID as `modelId`, sends `maxTokens: 128` and `temperature: 0`, retries one simulated `ThrottlingException`, then records input 41, output 29, total 70 tokens and retry count 1. No network request occurs in that test.

## Live status

The standard Boto3 configuration chain returned `UNCONFIGURED` for a default Region, and AWS CLI is not installed. No region or discovered model/inference-profile ID is available. Since spend approval for live smoke calls is also not recorded, live discovery and Bedrock invocation were intentionally not attempted.

Zero of the allowed maximum three live requests were used. The live path is unverified.

## Required next setup

Outside this repository, configure a standard AWS profile and select a Region. Then list available models/inference profiles in that Region, explicitly choose a Converse-compatible result, and approve a budget for no more than three synthetic smoke calls. The exact environment variables and commands are in `docs/CONTRACTS.md`.
