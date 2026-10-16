# Single-host EC2 deployment plan

Status: **prepared only; do not provision from this document.** The selected Region, domain, AWS account access, model access, and approved monthly budget are still required.

## Exact resource/change plan

Planning assumption for a priceable baseline: `us-east-1`, one `t4g.medium` (ARM64, 2 vCPU, 4 GiB) Amazon Linux 2023 EC2 instance, one 30 GiB encrypted gp3 EBS root/data volume, and one public IPv4 address. The instance runs Docker Compose from `/opt/paymentops` and has no SSH security-group rule; administration uses Systems Manager Session Manager.

| Layer | Change | Exposure / rationale |
|---|---|---|
| DNS + TLS | Create an `A` record for the approved `DEPLOY_DOMAIN` to the EC2 public IPv4. Caddy obtains and renews HTTPS certificates. | DNS and ports 80/443 must be ready before Caddy can issue a public certificate. |
| EC2 | Launch the stated ARM instance, encrypted gp3 volume, IMDSv2 required, detailed monitoring off initially, and an instance profile. | One host keeps the baseline cheap and reviewable. |
| Security group | Inbound TCP 80/443 from `0.0.0.0/0`; no inbound 22, 5432, 8000, or 8080. Outbound TCP 443 and UDP/TCP 53 as required for certificates, package/image retrieval, and SSM. | Only Caddy has host ports. Docker networks keep API, AI, and DB private. |
| Compose | Run Caddy, Spring API, FastAPI, and PostgreSQL on Docker networks. `postgres` and `ai` declare **no** host `ports`; API declares no host port. | Database and AI endpoints cannot be reached from the internet. |
| Public data safety | Force `PAYMENTOPS_ADAPTER_MODE=mock`; seed only the checked-in synthetic fixtures. | No paid model call or mutation is possible through public traffic before authentication exists. |
| Persistence | Named `paymentops_pgdata` volume resides on encrypted EBS; Caddy certificate data uses separate named volumes. | Instance termination must be disabled/reviewed or volumes preserved deliberately. |
| Backup | Daily `pg_dump` to `/var/backups/paymentops` retaining 14 days; daily EBS snapshots retained 7 days via AWS Backup or Data Lifecycle Manager after approval. Test a restore before calling this recoverable. | Local dump helps logical restore; snapshots cover host/volume recovery. Neither is provisioned yet. |

## IAM instance profile

Attach a custom role limited to the deployment account/Region. Start with Systems Manager Session Manager access and the specific CloudWatch log group/stream writes used by the host. Do **not** grant Bedrock, EC2 mutation, IAM mutation, S3, or Secrets Manager permissions in this public mock-only stage.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "SessionManagerChannels",
      "Effect": "Allow",
      "Action": ["ssm:UpdateInstanceInformation", "ssmmessages:CreateControlChannel", "ssmmessages:CreateDataChannel", "ssmmessages:OpenControlChannel", "ssmmessages:OpenDataChannel"],
      "Resource": "*"
    },
    {
      "Sid": "WriteOnlyPaymentOpsLogs",
      "Effect": "Allow",
      "Action": ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"],
      "Resource": "arn:aws:logs:REGION:ACCOUNT_ID:log-group:/paymentops/*:log-stream:*"
    }
  ]
}
```

If a future approved backup copy uses S3, add only `s3:PutObject` to the dedicated bucket/prefix and `s3:ListBucket` scoped to that prefix. If a future private Bedrock mode is approved, add only `bedrock:Converse` on the selected model/inference-profile ARN after model/Region selection; do not add it now.

## Versioned build, deploy, smoke, rollback

`IMAGE_TAG` is mandatory and should be a Git commit SHA or release tag. The deploy script builds `paymentops/{web,api,ai}:$IMAGE_TAG`, validates Compose, starts PostgreSQL, runs the existing idempotent fixture migration/seed, starts the stack, then calls HTTPS smoke.

```bash
cp infra/deploy.env.example infra/deploy.env
# Edit domain, strong local PostgreSQL password, and immutable IMAGE_TAG outside Git.
make deploy-config
DEPLOY_ENV_FILE=infra/deploy.env ./infra/scripts/deploy.sh
DEPLOY_ENV_FILE=infra/deploy.env ./infra/scripts/smoke.sh
DEPLOY_ENV_FILE=infra/deploy.env ./infra/scripts/backup-postgres.sh
DEPLOY_ENV_FILE=infra/deploy.env ./infra/scripts/rollback-app.sh PREVIOUS_IMAGE_TAG
```

`rollback-app.sh` rolls back Caddy/API/AI images only. It intentionally never reverses database migrations or fixture versions. Restore a database only from a tested logical dump or snapshot, following a human-reviewed incident decision.

## Monthly estimate — planning assumption only

All figures are USD, 730 hours/month, `us-east-1`, before tax, free-tier credits, data transfer, domain registration, support plan, and future authentication/WAF. Re-price in AWS Pricing Calculator after selecting a Region.

Official price references: [EBS gp3](https://aws.amazon.com/ebs/pricing/), [public IPv4](https://aws.amazon.com/vpc/pricing/), [CloudWatch Logs](https://aws.amazon.com/cloudwatch/pricing/), [EBS snapshot storage](https://aws.amazon.com/ebs/pricing/), and [Bedrock token pricing](https://aws.amazon.com/bedrock/pricing/).

| Item | Assumption | Monthly estimate |
|---|---:|---:|
| EC2 compute | `t4g.medium` at assumed $0.0336/hour × 730 | **$24.53** |
| EBS gp3 | 30 GiB × $0.08/GiB-month | **$2.40** |
| Public IPv4 | 1 × $0.005/hour × 730 | **$3.65** |
| CloudWatch Logs | 1 GB ingest × $0.50/GB; retain 1 GB × $0.03/GB-month | **$0.53** |
| EBS snapshots | up to 30 GiB unique changed data × $0.05/GB-month | **up to $1.50** |
| Bedrock in public mode | deterministic mock only | **$0.00** |
| **Planning total** | excluding transfer/domain/support | **about $32.61/month** |

Model pricing cannot be an approved estimate until a Region and model/inference profile are selected. For a clearly labeled illustration only, AWS currently lists Amazon Nova Lite at $0.06 per 1M input tokens and $0.24 per 1M output tokens: 1,000 requests/month with 1,000 input and 256 output tokens would be about **$0.12/month**. This is not a model selection, access confirmation, or spend approval.

## Prerequisites before any provisioning

1. AWS account and Region selection; verify ARM instance availability and current calculator estimate.
2. Approved `DEPLOY_DOMAIN`, DNS control, and email for certificate notices.
3. Approved monthly cap (recommend at least $40/month plus a model-specific cap) and billing alert.
4. Explicit approval to create EC2, EBS, public IPv4, IAM role, security group, backup plan, log group, and DNS record.
5. Later only: selected Bedrock model/inference profile, model access, and a separate approved model budget. Keep public Compose in mock mode until authentication/authorization exists.

## Prepared billing-alert change

`infra/aws/billing-alert.json` is a parameterized CloudFormation template, not a deployed resource. Before applying it, an account owner or Billing-console principal must enable **Billing preferences → Alert preferences → Receive CloudWatch Billing Alerts**; AWS may take about 15 minutes to publish the metric. In consolidated billing, this must be enabled by the management/payer account. When explicitly approved, apply the template with an authenticated AWS CLI in `us-east-1`, because `AWS/Billing` estimated-charge metrics are emitted there. It creates an SNS email subscription and an `EstimatedCharges` alarm at the approved threshold (the checked-in default is $40). The recipient must confirm the SNS email before notifications work.

The alarm is a delayed estimate and **not a hard spending cap**: it neither blocks provisioning nor stops an EC2 instance, so it must not substitute for a reviewed budget, limited access, or periodic billing checks.

## Availability trade-off

This is one availability zone, one EC2 host, one database volume, and one Caddy instance. Host, AZ, or volume failure takes the application down until restore/replacement. It intentionally avoids a load balancer, managed database, multi-AZ replication, and autoscaling to keep the portfolio baseline small and inexpensive. Backups reduce data-loss risk; they do not provide high availability.
