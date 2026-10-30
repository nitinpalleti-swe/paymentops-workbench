#!/usr/bin/env python3
"""Prove release-evaluation provenance before any held-out case is sent to an adapter."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def manifest(dataset_path, expected_split):
    values = rows(dataset_path)
    if not values or any(value.get("split") != expected_split or value.get("synthetic_only") is not True for value in values):
        raise ValueError("%s must contain only synthetic %s rows" % (dataset_path, expected_split))
    return {
        "path": str(dataset_path.relative_to(ROOT)),
        "sha256": digest(dataset_path),
        "case_count": len(values),
        "schema_versions": sorted({value["schema_version"] for value in values}),
        # Do not emit expected answer text in a preflight manifest. Case, source,
        # and rubric references are enough to trace a future sanitized result.
        "cases": [{"case_id": value["id"], "source_ids": value["relevant_evidence_ids"],
                   "rubric": value["scoring_rubric"], "label_review": value["label_review"]}
                  for value in values],
    }


def git_commit():
    result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True, check=True)
    return result.stdout.strip()


def main(argv):
    parser = argparse.ArgumentParser(description="Validate held-out release-evaluation provenance")
    parser.add_argument("--config", type=Path, default=ROOT / "infra" / "release" / "release-gate-v2.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    config = json.loads(args.config.read_text())
    heldout = ROOT / config["heldout_dataset"]
    adversarial = ROOT / config["adversarial_dataset"]
    result = {
        "release_config_version": config["release_config_version"],
        "release_commit": git_commit(),
        "config_sha256": digest(args.config),
        "heldout": manifest(heldout, "heldout"),
        "adversarial": manifest(adversarial, "adversarial"),
        "run_limit": config["release_rules"]["heldout_run_limit"],
        "status": "pending",
        "blockers": [],
    }
    if config.get("adapter_independence") != "independent_of_expected_facts":
        result["blockers"].append("adapter is not independent of held-out expected_facts")
    result["blockers"].append("factual-support review is missing")
    result["blockers"].append("task-rubric review is missing")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("PENDING: held-out/adversarial provenance manifest written; " + "; ".join(result["blockers"]))
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
