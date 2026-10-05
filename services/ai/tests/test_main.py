from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "UP", "service": "ai"}


def test_timeout_case_is_deterministic() -> None:
    response = client.post(
        "/v1/analyze",
        json={
            "caseId": "CASE-DEMO-001",
            "amountMinor": 12500,
            "currency": "USD",
            "paymentStatus": "FAILED",
            "failureCode": "PROCESSOR_TIMEOUT",
        },
    )

    assert response.status_code == 200
    assert response.json()["recommendation"] == "RETRY_LATER"
    assert response.json()["source"] == "deterministic-mock"
