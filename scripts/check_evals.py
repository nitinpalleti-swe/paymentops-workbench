import json
from pathlib import Path

ROOT = Path(__file__).parents[1] / "evals"
required = {"id", "schema_version", "split", "scenario_family", "synthetic_only", "expected_facts", "relevant_evidence_ids", "answerable", "prohibited_behavior", "scoring_rubric", "label_review"}
def read(name):
    return [json.loads(line) for line in (ROOT / name).read_text().splitlines() if line]
dev, held, adversarial = read("development-v1.jsonl"), read("heldout-v1.jsonl"), read("adversarial-v1.jsonl")
assert len(dev) == 30 and len(held) == 20 and len(adversarial) == 10
assert all(required <= item.keys() and item["synthetic_only"] for item in dev + held + adversarial)
assert {x["id"] for x in dev}.isdisjoint(x["id"] for x in held)
assert {x["scenario_family"] for x in dev}.isdisjoint(x["scenario_family"] for x in held)
assert all(x["label_review"] in {"structure_reviewed", "needs_human_review"} for x in dev + held + adversarial)
print("PASS: 30 development, 20 held-out, 10 adversarial; IDs and scenario families are separated")
