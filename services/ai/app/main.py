from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator
from typing import Optional

app = FastAPI(title="PaymentOps AI Service", version="0.1.0")


class AnalysisRequest(BaseModel):
    caseId: str = Field(min_length=1)
    amountMinor: int = Field(ge=0)
    currency: str
    paymentStatus: str = Field(min_length=1)
    failureCode: Optional[str] = None

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        normalized = value.upper()
        if len(normalized) != 3 or not normalized.isalpha():
            raise ValueError("currency must be a three-letter code")
        return normalized


class AnalysisResponse(BaseModel):
    caseId: str
    recommendation: str
    summary: str
    evidence: list[str]
    source: str = "deterministic-mock"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "UP", "service": "ai"}


@app.post("/v1/analyze", response_model=AnalysisResponse)
def analyze(request: AnalysisRequest) -> AnalysisResponse:
    evidence = [f"payment_status={request.paymentStatus}"]
    if request.failureCode:
        evidence.append(f"failure_code={request.failureCode}")

    if request.paymentStatus == "SUCCEEDED":
        recommendation = "NO_ACTION"
        summary = "Synthetic payment already succeeded; no action is needed."
    elif request.failureCode == "PROCESSOR_TIMEOUT":
        recommendation = "RETRY_LATER"
        summary = "Synthetic timeout case; retry after the processor recovers."
    elif request.failureCode == "DECLINED":
        recommendation = "REVIEW_DECLINE"
        summary = "Synthetic decline case; review the decline reason before any retry."
    else:
        recommendation = "MANUAL_REVIEW"
        summary = "Synthetic case does not match a deterministic rule; review it manually."

    return AnalysisResponse(
        caseId=request.caseId,
        recommendation=recommendation,
        summary=summary,
        evidence=evidence,
    )
