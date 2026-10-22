# Grounded investigation checkpoint — 2026-10-20

## Intended scope

Ground the existing deterministic review request in case-linked, tenant/date/version-eligible policy excerpts. Keep the path offline and preserve explicit insufficient-evidence behavior.

## Implemented progress

- Spring now retrieves policy sections for the policies linked to the selected synthetic case, using the same existing tenant scope, effective-date, and superseding-version eligibility filter as policy search.
- Each eligible policy section is added to the review request as a fact with its immutable section source ID. Rule flags use the retrieved section source ID when available, rather than an unverified policy label.
- A case with recorded events but no eligible policy excerpt is assigned `NO_POLICY_EVIDENCE`; Spring returns `insufficient_evidence` without calling the AI service.
- A case with neither event history nor eligible policy evidence returns an explicit Spring grounding result before a model-facing request would be constructed.

## Actual verification evidence

- `cd services/api && mvn test` compiled all 16 main sources and all four test sources.
- The suite ran nine tests. Eight passed; one newly added test failed:
  - `AiReviewControllerTest.marks_case_with_events_but_no_eligible_policy_excerpt_as_insufficient`
  - Expected two request facts; actual was three.
  - The actual third fact is the rule flag, correctly cited by its recorded event even without a policy excerpt.

## Blocker and handoff

Two focused repairs were already used for compile-time delimiter errors in the newly edited request construction. Per the session rule, no third repair was attempted. The current code and failing test are intentionally preserved as an uncommitted checkpoint.

Next session: decide whether the test should assert the correct three-fact contract, then rerun the targeted Spring suite before any broader offline or browser checks. Do not claim this slice is complete until the test suite passes.
