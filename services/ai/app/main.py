import asyncio
import logging
import os
import uuid
from typing import Any, Optional

from fastapi import FastAPI

from .adapter import BedrockConverseAdapter, DeterministicMockAdapter, ModelAdapter
from .contracts import AnalysisRequest, AnalysisResponse, BoundaryError, validate_adapter_output


def provider_error(request: AnalysisRequest, code: str, message: str, retryable: bool) -> AnalysisResponse:
    return AnalysisResponse(case_id=request.case_id, state="provider_error", issue_category=request.issue_category,
        facts=[], missing_info=["Validated adapter response"],
        next_step="Keep the case in human review; do not infer an investigation outcome.",
        review_status="required", source="ai-service-boundary",
        error=BoundaryError(code=code, message=message, retryable=retryable))


def adapter_from_environment() -> ModelAdapter:
    mode = os.getenv("PAYMENTOPS_ADAPTER_MODE", "mock").lower()
    if mode == "mock":
        return DeterministicMockAdapter()
    if mode == "bedrock":
        return BedrockConverseAdapter(
            model_id=os.getenv("BEDROCK_MODEL_ID", ""), region=os.getenv("BEDROCK_REGION", ""),
            max_output_tokens=int(os.getenv("BEDROCK_MAX_OUTPUT_TOKENS", "256")),
            timeout_seconds=float(os.getenv("BEDROCK_TIMEOUT_SECONDS", "8")),
        )
    raise ValueError("PAYMENTOPS_ADAPTER_MODE must be mock or bedrock")


def create_app(adapter: Optional[ModelAdapter] = None, deadline_seconds: Optional[float] = None) -> FastAPI:
    app = FastAPI(title="PaymentOps AI Service", version="0.2.0")
    model_adapter = adapter or adapter_from_environment()
    default_deadline = "9" if isinstance(model_adapter, BedrockConverseAdapter) else "0.25"
    timeout = deadline_seconds if deadline_seconds is not None else float(os.getenv("PAYMENTOPS_AI_DEADLINE_SECONDS", default_deadline))
    logger = logging.getLogger("paymentops.ai")

    @app.middleware("http")
    async def request_context(request, call_next):
        request_id = str(uuid.uuid4())
        response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        logger.info("request_completed request_id=%s path=%s status=%s", request_id, request.url.path, response.status_code)
        return response

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "UP", "service": "ai"}

    @app.post("/v1/analyze", response_model=AnalysisResponse)
    async def analyze(request: AnalysisRequest) -> AnalysisResponse:
        try:
            raw: Any = await asyncio.wait_for(asyncio.to_thread(model_adapter.analyze, request), timeout=timeout)
        except asyncio.TimeoutError:
            return provider_error(request, "provider_timeout", "Adapter exceeded the request deadline.", True)
        except Exception as error:
            status_code = getattr(error, "status_code", None)
            if status_code == 429:
                return provider_error(request, "provider_rate_limited", "Provider rate limit reached; no repeated request was made.", True)
            return provider_error(request, "provider_failure", "Adapter failed before returning a response.", True)
        try:
            return validate_adapter_output(raw, request)
        except Exception:
            return provider_error(request, "invalid_provider_output", "Adapter output failed contract validation.", False)

    return app


app = create_app()
