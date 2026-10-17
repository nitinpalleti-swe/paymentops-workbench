---
policyId: POL-DELAY
version: 1
effectiveDate: 2026-10-01
tenantScope: ALL
title: Settlement delay
---

## Rule

Flag DELAYED_SETTLEMENT when the earliest capture is more than 24 hours before observedAt and neither settlement nor reversal exists. Exactly 24 hours does not qualify. This invented threshold is not a rail SLA.
