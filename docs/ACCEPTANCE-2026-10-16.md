# AWS demonstration checkpoint — 2026-10-16

Status: **prepared only; no AWS resource, DNS record, HTTPS endpoint, billing alarm, or model call was created.**

## Local evidence

```text
$ make billing-alert-config
python3 -m json.tool infra/aws/billing-alert.json >/dev/null
exit 0

$ IMAGE_TAG=local-20261016 DEPLOY_DOMAIN=workbench.example.com \
  POSTGRES_DB=paymentops POSTGRES_USER=paymentops POSTGRES_PASSWORD=local_validation_only \
  docker compose -f infra/compose.production.yaml config -q
exit 0
```

The local production configuration check confirmed that `PAYMENTOPS_ADAPTER_MODE` is fixed to `mock` and that the API, AI, and PostgreSQL services declare no production host ports. Caddy is the only service intended to expose 80/443.

```text
$ make test
Vite production build: 29 modules
Spring: 7 tests passed
FastAPI: 6 tests passed
exit 0

$ git diff --check
exit 0
```

## Prepared change

`infra/aws/billing-alert.json` parameterizes an SNS email subscription and an `AWS/Billing` `EstimatedCharges` CloudWatch alarm. The default threshold is $40, but no email or account-specific data is stored in the repository. The intended command is documented in `infra/README.md` and must run in `us-east-1` after explicit approval. An account owner or Billing-console principal must first enable **Receive CloudWatch Billing Alerts**; AWS may take about 15 minutes to publish the metric. Email confirmation is also required before notifications are operational.

The alarm is an estimate/notification, not a hard spending cap; it cannot block AWS spending or stop an EC2 instance.

## Blocker and deliberately unrun acceptance checks

The AWS CLI is not installed on this machine, and the repository records no approved AWS account session, deployment Region, domain/DNS control, monthly budget, resource-creation permission, or billing-alert recipient. Therefore external HTTPS loading, public health/case checks, private-port probing, deployed commit/image capture, CloudWatch logs, and a live billing-alarm verification were not attempted. No AWS session or resource was touched.
