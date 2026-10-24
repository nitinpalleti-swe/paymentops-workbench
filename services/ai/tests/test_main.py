import json
import time

from fastapi.testclient import TestClient

from app.adapter import BedrockConverseAdapter, DeterministicMockAdapter
from app.contracts import AnalysisRequest, validate_adapter_output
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


class RateLimitedAdapter:
    def analyze(self, request):
        error = RuntimeError("rate limited")
        error.status_code = 429
        raise error


def test_rate_limit_becomes_bounded_structured_error_with_request_id() -> None:
    response = TestClient(create_app(adapter=RateLimitedAdapter())).post("/v1/analyze", json=VALID_REQUEST)
    assert response.status_code == 200
    assert response.json()["error"]["code"] == "provider_rate_limited"
    assert response.json()["error"]["retryable"] is True
    assert response.headers["X-Request-Id"]


class TransientError(Exception):
    response = {"Error": {"Code": "ThrottlingException"}}


class RetryingBedrockClient:
    def __init__(self) -> None:
        self.calls = 0
        self.request = None

    def converse(self, **kwargs):
        self.calls += 1
        self.request = kwargs
        if self.calls == 1:
            raise TransientError()
        return {
            "output": {"message": {"content": [{"text": json.dumps({
                "case_id": "CASE-003", "state": "success", "issue_category": "DUPLICATE_EVENT",
                "facts": VALID_REQUEST["facts"], "missing_info": [], "next_step": "Review cited facts.",
                "review_status": "required",
            })}]}},
            "usage": {"inputTokens": 41, "outputTokens": 29, "totalTokens": 70},
        }


def test_bedrock_adapter_uses_converse_once_retry_and_records_usage() -> None:
    client = RetryingBedrockClient()
    adapter = BedrockConverseAdapter("discovered-profile", "us-west-2", max_output_tokens=128, client=client)
    raw = adapter.analyze(AnalysisRequest.model_validate(VALID_REQUEST))
    response = validate_adapter_output(raw, AnalysisRequest.model_validate(VALID_REQUEST))
    assert client.calls == 2
    assert client.request["modelId"] == "discovered-profile"
    assert client.request["inferenceConfig"] == {"maxTokens": 128, "temperature": 0}
    assert response.model_run.model_id == "discovered-profile"
    assert response.model_run.retry_count == 1
    assert response.model_run.total_tokens == 70
