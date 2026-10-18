"""Live synthetic acceptance checks for versioned policy ingestion."""
import os
from pathlib import Path
import subprocess
import sys

from database import execute

ROOT = Path(__file__).resolve().parents[1]


def run_ingest(dimensions="8", expected_success=True):
    environment = os.environ.copy()
    environment["POLICY_EMBEDDING_DIMENSIONS"] = dimensions
    result = subprocess.run([sys.executable, str(ROOT / "scripts/policy_ingest.py")], cwd=ROOT,
                            env=environment, text=True, capture_output=True)
    if expected_success:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode != 0, result.stdout + result.stderr
    return result


def scalar(sql):
    return execute(sql, tuples_only=True).strip()


def main():
    run_ingest()
    first = scalar("SELECT string_agg(policy_id || '@' || policy_version || ':' || content_hash, ',' ORDER BY section_id) FROM policy_sections;")
    run_ingest()
    second = scalar("SELECT string_agg(policy_id || '@' || policy_version || ':' || content_hash, ',' ORDER BY section_id) FROM policy_sections;")
    assert first == second
    assert scalar("SELECT count(*) FROM policy_sections;") == "8"
    assert scalar("SELECT count(*) FROM policy_sections WHERE policy_id='POL-DELAY' AND policy_version=2;") == "1"
    assert scalar("SELECT count(*) FROM policy_sections WHERE policy_id='POL-REVIEW' AND policy_version=2 AND tenant_scope='TENANT-ALPHA';") == "1"
    assert scalar("SELECT count(*) FROM policy_sections s JOIN policy_embedding_cache e USING (content_hash,embedding_model) WHERE vector_dims(e.embedding)=s.embedding_dimensions AND length(s.chunk_text)>0 AND s.source_path<>'';") == "8"
    mismatch = run_ingest(dimensions="7", expected_success=False)
    assert "embedding dimension mismatch" in mismatch.stderr
    print("PASS: policy releases re-ingest idempotently; eight source sections retain provenance; version and tenant scope are separate; dimension mismatch fails clearly")


if __name__ == "__main__":
    main()
