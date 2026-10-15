"""Typed contract between the Spring business API and model-facing adapters.

All identifiers in this module refer only to synthetic fixture evidence.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class Fact(BaseModel):
    fact_id: str = Field(min_length=1)
    value: str = Field(min_length=1)
    source_ids: list[str] = Field(min_length=1)

    @field_validator("source_ids")
    @classmethod
    def distinct_source_ids(cls, values: list[str]) -> list[str]:
        if any(not value.strip() for value in values):
            raise ValueError("source_ids must not contain blank values")
        if len(values) != len(set(values)):
            raise ValueError("source_ids must be unique within a fact")
        return values


class AnalysisRequest(BaseModel):
    case_id: str = Field(min_length=1)
    issue_category: str = Field(min_length=1)
    facts: list[Fact] = Field(min_length=1)
    allowed_source_ids: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def sources_must_be_allowed(self) -> "AnalysisRequest":
        allowed = set(self.allowed_source_ids)
        unknown = sorted({source for fact in self.facts for source in fact.source_ids} - allowed)
        if unknown:
            raise ValueError(f"unknown source_ids: {', '.join(unknown)}")
        return self


class BoundaryError(BaseModel):
    code: str
    message: str
    retryable: bool


class ModelRun(BaseModel):
    provider: str
    model_id: str = Field(min_length=1)
    region: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    max_output_tokens: int = Field(gt=0)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    latency_ms: int = Field(ge=0)
    retry_count: int = Field(ge=0, le=1)


class AnalysisResponse(BaseModel):
    case_id: str = Field(min_length=1)
    state: Literal["success", "insufficient_evidence", "provider_error"]
    issue_category: str = Field(min_length=1)
    facts: list[Fact]
    missing_info: list[str]
    next_step: str = Field(min_length=1)
    review_status: Literal["required", "not_required"]
    source: str = Field(min_length=1)
    error: Optional[BoundaryError] = None
    model_run: Optional[ModelRun] = None


def validate_adapter_output(raw: object, request: AnalysisRequest) -> AnalysisResponse:
    """Reject malformed output and output that cites evidence outside the request."""
    response = AnalysisResponse.model_validate(raw)
    if response.case_id != request.case_id:
        raise ValueError("adapter response case_id does not match request")
    allowed = set(request.allowed_source_ids)
    unknown = sorted({source for fact in response.facts for source in fact.source_ids} - allowed)
    if unknown:
        raise ValueError(f"adapter response contains unknown source_ids: {', '.join(unknown)}")
    return response
