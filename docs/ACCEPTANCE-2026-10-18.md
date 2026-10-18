# Retrieval comparison checkpoint — 2026-10-18

Status: **API acceptance passed locally; browser rendering of the new panel remains unverified.** No AWS, Bedrock, S3, or paid model call occurred.

## Actual API evidence

```text
$ make retrieval-check
RQ-001 keyword=['POL-TIMELINE@1#rule'] recall@3=1/1; vector-offline=['POL-MISSING@1#rule', 'POL-TIMELINE@1#rule', 'POL-DELAY@1#rule'] recall@3=1/1
RQ-002 keyword=['POL-DUPLICATE@1#rule'] recall@3=1/1; vector-offline=['POL-TIMELINE@1#rule', 'POL-MISSING@1#rule', 'POL-REVERSAL@1#rule'] recall@3=0/1
RQ-003 keyword=['POL-REVIEW@2#rule'] recall@3=1/1; vector-offline=['POL-DUPLICATE@1#rule', 'POL-REVIEW@2#rule', 'POL-DELAY@1#rule'] recall@3=1/1
RQ-004 keyword=['POL-REVIEW@1#rule'] recall@3=1/1; vector-offline=['POL-DUPLICATE@1#rule', 'POL-TIMELINE@1#rule', 'POL-REVIEW@1#rule'] recall@3=1/1
RQ-005 keyword=[] recall@3=N/A; vector-offline=[] recall@3=N/A
PASS: server-side tenant and effective-version filters exclude POL-REVIEW@2 for Beta and superseded POL-DELAY@1 after 2026-10-15
```

Keyword retrieval achieved `4/4` recall across the four answerable development labels. The deterministic vector fixture missed `RQ-002`; it is correctly shown as offline-only and is not a retrieval-quality claim. The no-answer query returned no result in both modes through the conservative lexical-evidence gate.

`make policy-check` passed after ingesting eight policy sections, including the tenant-scoped `POL-REVIEW@2`; `make test` passed with Vite (29 modules), Spring (8 tests), and FastAPI (6 tests).

## Browser blocker

An existing local process occupied port 5173. The new Vite process therefore used port 5174, while the intentional local CORS policy accepts only `http://localhost:5173`; the browser showed `Failed to fetch` before it could load cases or the new panel. Two focused repairs had already been used on the live retrieval path (development query wording, then SQL whitespace). Per the session rule, no third repair was attempted. Stop or identify the existing 5173 process, then start the web app on 5173 and exercise the **Policy evidence search** panel before describing its browser behavior as verified.
