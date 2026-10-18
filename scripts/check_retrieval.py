"""Live development retrieval checks. Requires PostgreSQL, ingested sources, and Spring."""
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
API = os.environ.get("API_BASE_URL", "http://localhost:8080")


def search(item, strategy):
    params = dict(tenantId=item["tenantId"], asOf=item["asOf"], query=item["query"], strategy=strategy, limit=3)
    with urlopen(f"{API}/api/policies/search?{urlencode(params)}", timeout=10) as response:
        assert response.status == 200
        return json.load(response)


def source_ids(response):
    return [result["sourceId"] for result in response["results"]]


def recall(expected, actual):
    return "N/A" if not expected else f"{len(set(expected) & set(actual))}/{len(expected)}"


def main():
    data = json.loads((ROOT / "fixtures/retrieval/v1/development-queries.json").read_text())
    for item in data["queries"]:
        keyword = search(item, "keyword")
        vector = search(item, "vector")
        expected = item["relevantSourceIds"]
        keyword_ids, vector_ids = source_ids(keyword), source_ids(vector)
        assert set(expected) <= set(keyword_ids), (item["id"], expected, keyword_ids)
        if not expected:
            assert keyword_ids == vector_ids == [], item["id"]
        print(f"{item['id']} keyword={keyword_ids} recall@3={recall(expected, keyword_ids)}; vector-offline={vector_ids} recall@3={recall(expected, vector_ids)}")

    alpha = {"tenantId": "TENANT-ALPHA", "asOf": "2026-10-04", "query": "synthetic alpha reviewers"}
    beta = {"tenantId": "TENANT-BETA", "asOf": "2026-10-04", "query": "humans review scenarios"}
    future = {"tenantId": "TENANT-ALPHA", "asOf": "2026-10-16", "query": "future settlement delay"}
    assert source_ids(search(alpha, "keyword")) == ["POL-REVIEW@2#rule"]
    assert source_ids(search(beta, "keyword")) == ["POL-REVIEW@1#rule"]
    assert source_ids(search(future, "keyword")) == ["POL-DELAY@2#rule"]
    print("PASS: server-side tenant and effective-version filters exclude POL-REVIEW@2 for Beta and superseded POL-DELAY@1 after 2026-10-15")


if __name__ == "__main__":
    main()
