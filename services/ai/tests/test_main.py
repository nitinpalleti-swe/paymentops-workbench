import time

from fastapi.testclient import TestClient

from app.adapter import DeterministicMockAdapter
from app.main import create_app


VALID_REQUEST = {
    "case_id": "CASE-003",
    "issue_category": "DUPLICATE_EVENT",
    "facts": [{"fact_id": "recorded_status", "value": "SETTLED", "source_ids": ["EVT-003-C"]}],
    "allowed_source_ids": ["EVT-003-C", "POL-DUPLICATE@1"],
}


def test_health() -> None:
    response = TestClient(create_app()).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "UP", "service": "ai"}


def test_valid_deterministic_output_is_contract_valid() -> None:
    response = TestClient(create_app()).post("/v1/analyze", json=VALID_REQUEST)
    assert response.status_code == 200
    body = response.json()
    assert body["state"] == "success"
    assert body["facts"][0]["source_ids"] == ["EVT-003-C"]
    assert body["error"] is None


def test_request_rejects_unknown_source_id() -> None:
    invalid = {**VALID_REQUEST, "facts": [{"fact_id": "x", "value": "y", "source_ids": ["EVT-NOT-ALLOWED"]}]}
    response = TestClient(create_app()).post("/v1/analyze", json=invalid)
    assert response.status_code == 422
    assert "unknown source_ids" in response.text


class MalformedAdapter:
    def analyze(self, request):
        return {"case_id": request.case_id, "state": "success"}


def test_malformed_adapter_output_becomes_structured_provider_error() -> None:
    response = TestClient(create_app(adapter=MalformedAdapter())).post("/v1/analyze", json=VALID_REQUEST)
    assert response.status_code == 200
    assert response.json()["state"] == "provider_error"
    assert response.json()["error"]["code"] == "invalid_provider_output"


class SlowAdapter:
    def analyze(self, request):
        time.sleep(0.03)
        return DeterministicMockAdapter().analyze(request)


def test_adapter_timeout_becomes_structured_provider_error() -> None:
    response = TestClient(create_app(adapter=SlowAdapter(), deadline_seconds=0.001)).post("/v1/analyze", json=VALID_REQUEST)
    assert response.status_code == 200
    assert response.json()["state"] == "provider_error"
    assert response.json()["error"]["code"] == "provider_timeout"
