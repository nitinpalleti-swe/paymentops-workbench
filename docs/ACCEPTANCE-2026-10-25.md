# Eval dataset acceptance — 2026-10-25

- Generated versioned, synthetic-only Eval Gate fixtures: 30 development examples, 20 frozen held-out examples, and 10 separately stored adversarial examples.
- Every record has expected facts, relevant evidence IDs, answerability, prohibited behavior, and a weighted scoring rubric. Ambiguity and missing-evidence held-out labels are flagged `needs_human_review`.
- `make evals-check` passed: count, required-field, synthetic-only, unique-ID, and development/held-out scenario-family separation checks passed.

This is a structural dataset baseline, not a model-performance claim. Do not inspect held-out answers during later development.
