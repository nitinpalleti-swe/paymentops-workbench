"""Validate the controlled mock performance report without inventing a target."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
OUT = ROOT / "evals" / "out" / "performance-mock-v1.json"
subprocess.run([sys.executable, str(ROOT / "scripts" / "benchmark_eval_gate.py"),
                "--performance-config", str(ROOT / "evals" / "configs" / "performance-mock-v1.json"),
                "--output", str(OUT)], check=True)
report = json.loads(OUT.read_text())
assert report["performance_config"]["mode"] == "mock-only"
assert report["live_model_latency"] == "not_measured"
assert len(report["variants"]) == 2
for variant in report["variants"]:
    summary = variant["summary"]
    assert summary["request_count"] == 60
    assert summary["errors"] == 0
    assert summary["estimated_cost_usd"] == 0.0
    assert summary["quality"]["fact_match"] == {"numerator": 120, "denominator": 120}
    assert summary["quality"]["retrieval_recall_at_k"] == {"numerator": 120, "denominator": 120}
    assert summary["quality"]["manual_claim_support"] == "unscored"
    assert set(summary["timings"]) == {"retrieval", "provider", "tools", "total"}
print("PASS: mock performance report records correlated timings, zero-cost usage, and unchanged quality")
