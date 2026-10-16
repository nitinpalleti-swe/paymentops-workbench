# Deployment-baseline acceptance evidence — 2026-10-15

No AWS resource, domain record, IAM role, security group, volume, backup plan, model call, or paid service was provisioned. All validation was local.

## Local configuration and build checks

```text
$ IMAGE_TAG=local-20261015 DEPLOY_DOMAIN=workbench.example.com \
  POSTGRES_DB=paymentops POSTGRES_USER=paymentops POSTGRES_PASSWORD=local_validation_only \
  docker compose -f infra/compose.production.yaml config -q
PASS: production Compose configuration is valid
```

The three local ARM64 images built successfully with the immutable validation tag:

```text
paymentops/web:local-20261015
paymentops/api:local-20261015
paymentops/ai:local-20261015
```

`caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile` returned `Valid configuration` with the placeholder domain. Caddy formatting was then normalized.

## Verified security properties

- Only Caddy maps host ports `80` and `443`.
- Spring API, FastAPI, and PostgreSQL have no production host-port mapping.
- The internal Docker network contains API, AI, and database traffic; the public Caddy service can reach the API only.
- Production Compose pins `PAYMENTOPS_ADAPTER_MODE=mock`; no publicly reachable request can select Bedrock or move money.
- PostgreSQL data and Caddy certificate state are named persistent Docker volumes. The planned EC2 EBS volume/backup schedule is documented but unprovisioned.

## Cost basis and live status

The estimate in `infra/EC2_DEPLOYMENT_PLAN.md` is a `us-east-1` planning assumption, not an approved Region or spend commitment. It cites the official EBS, VPC public IPv4, CloudWatch, EBS snapshot, and Bedrock pricing pages. Model cost remains `$0` for the public mock-only configuration; no model has been selected or invoked.

## Remaining prerequisites

AWS account/Region, approved domain and DNS control, explicit monthly budget, and authorization to create the listed resources are absent. Deployment scripts are ready but were not run against AWS.
