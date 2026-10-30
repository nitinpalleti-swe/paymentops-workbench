"""Acceptance check: release preflight must block unsafe held-out execution."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
OUT = ROOT / "evals" / "out" / "release-evaluation-preflight-v2.json"
result = subprocess.run([sys.executable, str(ROOT / "scripts" / "release_eval_preflight.py"), "--output", str(OUT)])
assert result.returncode == 2, result.returncode
manifest = json.loads(OUT.read_text())
assert manifest["status"] == "pending"
assert manifest["heldout"]["case_count"] == 20
assert manifest["adversarial"]["case_count"] == 10
assert manifest["run_limit"] == 1
assert "adapter is not independent of held-out expected_facts" in manifest["blockers"]
print("PASS: held-out release run safely blocked; provenance manifest records 20 held-out and 10 adversarial cases")
