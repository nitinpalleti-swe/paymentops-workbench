"""Ingest versioned, local synthetic policy sections and deterministic embeddings."""
import hashlib
import math
import os
from pathlib import Path
import re
import sys

from database import execute, guarded, quote

ROOT = Path(__file__).resolve().parents[1]
POLICY_ROOTS = (ROOT / "fixtures/policies/v1", ROOT / "fixtures/policies/v2", ROOT / "fixtures/policies/v3")
REQUIRED_FIELDS = {"policyId", "version", "effectiveDate", "tenantScope", "title"}


class OfflineHashEmbeddingAdapter:
    """Stable offline test vectors; they are not semantic embeddings or provider output."""

    def __init__(self, model, dimensions):
        if not 1 <= dimensions <= 1024:
            raise ValueError("POLICY_EMBEDDING_DIMENSIONS must be between 1 and 1024")
        self.model = model
        self.dimensions = dimensions

    def embed(self, text):
        values = []
        for index in range(self.dimensions):
            digest = hashlib.sha256(f"{self.model}:{index}:{text}".encode()).digest()
            values.append((int.from_bytes(digest[:8], "big") / 2**64) * 2 - 1)
        norm = math.sqrt(sum(value * value for value in values))
        return "[" + ",".join(f"{value / norm:.8f}" for value in values) + "]"


def adapter_from_environment():
    provider = os.environ.get("POLICY_EMBEDDING_PROVIDER", "offline")
    model = os.environ.get("POLICY_EMBEDDING_MODEL", "offline-hash-v1")
    dimensions = int(os.environ.get("POLICY_EMBEDDING_DIMENSIONS", "8"))
    if provider != "offline":
        raise RuntimeError(
            "Only POLICY_EMBEDDING_PROVIDER=offline is enabled. Configure and approve a selected "
            "provider Region/model before adding a paid embedding adapter."
        )
    return OfflineHashEmbeddingAdapter(model, dimensions)


def parse_document(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = re.match(r"^---\n(.*?)\n---\n\n?(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError(f"{path}: expected simple front matter bounded by ---")
    metadata = {}
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"{path}: malformed front matter line {line!r}")
        metadata[key.strip()] = value.strip()
    missing = REQUIRED_FIELDS - metadata.keys()
    if missing:
        raise ValueError(f"{path}: missing fields {sorted(missing)}")
    metadata["version"] = int(metadata["version"])
    sections = []
    for heading, body in re.findall(r"^## +(.+?)\n\n(.*?)(?=^## |\Z)", match.group(2), re.MULTILINE | re.DOTALL):
        slug = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
        chunk = f"{metadata['title']}\n{heading}\n{body.strip()}"
        sections.append((slug, chunk))
    if not sections:
        raise ValueError(f"{path}: expected at least one level-two section")
    return metadata, sections


def load_release(folder, adapter):
    manifest_path = folder / "manifest.json"
    raw = manifest_path.read_bytes()
    import json
    manifest = json.loads(raw)
    if manifest.get("sourceStorage") != "local-fixtures":
        raise ValueError(f"{manifest_path}: only local-fixtures source storage is configured")
    release_id = manifest["releaseId"]
    documents = []
    for relative_path in manifest["documents"]:
        path = folder / relative_path
        metadata, sections = parse_document(path)
        for slug, chunk_text in sections:
            documents.append({
                "policy_id": metadata["policyId"],
                "policy_version": metadata["version"],
                "section_id": f"{metadata['policyId']}@{metadata['version']}#{slug}",
                "effective_date": metadata["effectiveDate"],
                "tenant_scope": metadata["tenantScope"],
                "source_path": path.relative_to(ROOT).as_posix(),
                "content_hash": hashlib.sha256(chunk_text.encode()).hexdigest(),
                "chunk_text": chunk_text,
                "embedding": adapter.embed(chunk_text),
            })
    return release_id, hashlib.sha256(raw).hexdigest(), documents


def assert_cached_dimensions(records, adapter):
    for record in records:
        sql = (
            "SELECT embedding_dimensions FROM policy_embedding_cache "
            f"WHERE content_hash={quote(record['content_hash'])} "
            f"AND embedding_model={quote(adapter.model)};"
        )
        existing = [line for line in execute(sql, tuples_only=True).splitlines() if line]
        if existing and int(existing[0]) != adapter.dimensions:
            raise RuntimeError(
                f"embedding dimension mismatch for {record['section_id']}: cached {existing[0]}, "
                f"configured {adapter.dimensions}; use a new model version or migrate deliberately"
            )


def ingest_release(folder, adapter):
    release_id, checksum, records = load_release(folder, adapter)
    assert_cached_dimensions(records, adapter)
    sql = [
        f"INSERT INTO policy_source_releases(release_id,checksum) VALUES ({quote(release_id)},{quote(checksum)});"
    ]
    for record in records:
        sql.append(
            "INSERT INTO policy_embedding_cache(content_hash,embedding_model,embedding_dimensions,embedding) VALUES "
            f"({quote(record['content_hash'])},{quote(adapter.model)},{adapter.dimensions},{quote(record['embedding'])}::vector) "
            "ON CONFLICT (content_hash,embedding_model) DO NOTHING;"
        )
        sql.append(
            "INSERT INTO policy_sections(policy_id,policy_version,section_id,effective_date,tenant_scope,source_release_id,source_path,content_hash,chunk_text,embedding_model,embedding_dimensions) VALUES "
            f"({quote(record['policy_id'])},{record['policy_version']},{quote(record['section_id'])},{quote(record['effective_date'])},{quote(record['tenant_scope'])},{quote(release_id)},{quote(record['source_path'])},{quote(record['content_hash'])},{quote(record['chunk_text'])},{quote(adapter.model)},{adapter.dimensions});"
        )
    execute(guarded(release_id, checksum, "policy_source_releases", "\n".join(sql), key_column="release_id"))
    print(f"Policy source release verified: {release_id}; sections={len(records)}; model={adapter.model}; dimensions={adapter.dimensions}")


def main():
    adapter = adapter_from_environment()
    for folder in POLICY_ROOTS:
        ingest_release(folder, adapter)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError) as error:
        print(f"policy ingestion failed: {error}", file=sys.stderr)
        sys.exit(2)
