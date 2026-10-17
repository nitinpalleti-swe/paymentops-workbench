---
policyId: POL-DELAY
version: 2
effectiveDate: 2026-10-15
tenantScope: ALL
title: Settlement delay revision
---

## Rule

For future synthetic scenarios, flag DELAYED_SETTLEMENT when the earliest capture is more than 36 hours before observedAt and neither settlement nor reversal exists. This version is stored for retrieval-version tests only; existing fixture rules remain on POL-DELAY@1 until deliberately migrated.
