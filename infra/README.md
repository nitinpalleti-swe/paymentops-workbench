# Infrastructure

The reviewed single-host deployment package is deliberately prepared-only. It contains Docker production configuration, Caddy HTTPS routing, deploy/backup/rollback scripts, and a parameterized billing-alert template. No cloud resources are defined or provisioned by local validation, and no paid calls are made.

## Billing alert

`aws/billing-alert.json` creates one SNS email subscription and one `AWS/Billing` `EstimatedCharges` CloudWatch alarm. It is intentionally parameterized: do not put an email address, account number, or credentials in Git. It is a notification only; it cannot prevent charges or stop an instance.

Validate the checked-in JSON without AWS access:

```bash
make billing-alert-config
```

Before deployment, an account owner (or a principal with Billing-console access) must enable **Billing preferences → Alert preferences → Receive CloudWatch Billing Alerts**. AWS says this can take about 15 minutes before the estimated-charge metric is available. In consolidated billing, enable it in the management/payer account.

Only after the account owner has approved the `us-east-1` billing alarm, an email recipient, and the monthly threshold, deploy it from an authenticated AWS CLI session in `us-east-1`:

```bash
aws cloudformation deploy \
  --region us-east-1 \
  --stack-name paymentops-billing-alert \
  --template-file infra/aws/billing-alert.json \
  --parameter-overrides NotificationEmail='approved-email@example.com' MonthlyThresholdUsd=40
```

Confirm the email subscription before treating the alarm as operational. The rest of the EC2 resources may be in the approved deployment Region, but this billing metric alarm must be created in `us-east-1`.
