"""Acceptance check for reproducible Eval Gate reports and configuration reuse."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
OUT = ROOT / "evals" / "out"

def run(name, config):
    target = OUT / name
    subprocess.run([sys.executable, str(ROOT / "evals" / "eval_gate.py"), "--dataset", str(ROOT / "evals" / "development-v1.jsonl"),
                    "--config", str(ROOT / "evals" / "configs" / config), "--output-dir", str(target)], check=True)
    return json.loads((target / "run.json").read_text())

shutil.rmtree(OUT, ignore_errors=True)
primary = run("paymentops-mock", "paymentops-mock-v1.json")
assert (OUT / "paymentops-mock" / "report.html").is_file()
assert primary["summaries"]["grounded"]["errors"] == 0
assert primary["summaries"]["grounded"]["retrieval_recall_at_k"] == {"k": 2, "numerator": 60, "denominator": 60}
assert all(row["scoring"]["manual_claim_support"] == "unscored" for row in primary["workflows"]["grounded"])
secondary = run("second-mock", "second-mock-v1.json")
assert secondary["endpoint"] == "fixture://second-mock-v1"
assert secondary["summaries"]["grounded"]["errors"] == 1
print("PASS: offline reports reproducible; manual claims unscored; second configured endpoint records one error")
