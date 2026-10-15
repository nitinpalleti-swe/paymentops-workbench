"""Provider-neutral adapter seam. It is intentionally not an agent framework."""

import json
import time
from typing import Any, Optional, Protocol

from .contracts import AnalysisRequest


class ModelAdapter(Protocol):
    def analyze(self, request: AnalysisRequest) -> dict[str, Any]:
        """Return untrusted provider-shaped data for schema validation."""


class DeterministicMockAdapter:
    """Offline development adapter; it never calls a model or network service."""

    def analyze(self, request: AnalysisRequest) -> dict[str, Any]:
        if request.issue_category == "NO_EVENTS":
            return {
                "case_id": request.case_id, "state": "insufficient_evidence",
                "issue_category": request.issue_category, "facts": request.facts,
                "missing_info": ["Recorded event timeline"],
                "next_step": "Request the missing synthetic event history before interpretation.",
                "review_status": "required", "source": "deterministic-mock", "error": None, "model_run": None,
            }
        return {
            "case_id": request.case_id, "state": "success", "issue_category": request.issue_category,
            "facts": request.facts, "missing_info": [],
            "next_step": "Human reviewer should assess the cited synthetic facts and policy context.",
            "review_status": "required", "source": "deterministic-mock", "error": None, "model_run": None,
        }


class BedrockConverseAdapter:
    """Optional Bedrock Converse adapter using boto3's default AWS credential chain."""

    prompt_version = "payment-investigation-summary-v1"
    transient_error_codes = {"InternalServerException", "ModelNotReadyException", "ServiceUnavailableException", "ThrottlingException"}

    def __init__(self, model_id: str, region: str, max_output_tokens: int = 256,
                 timeout_seconds: float = 8.0, client: Optional[Any] = None) -> None:
        if not model_id or not region:
            raise ValueError("BEDROCK_MODEL_ID and BEDROCK_REGION are required for bedrock mode")
        if max_output_tokens < 1 or max_output_tokens > 1024:
            raise ValueError("BEDROCK_MAX_OUTPUT_TOKENS must be between 1 and 1024")
        self.model_id = model_id
        self.region = region
        self.max_output_tokens = max_output_tokens
        if client is None:
            import boto3
            from botocore.config import Config
            client = boto3.client("bedrock-runtime", region_name=region,
                                  config=Config(connect_timeout=timeout_seconds, read_timeout=timeout_seconds,
                                                retries={"max_attempts": 0, "mode": "standard"}))
        self.client = client

    def analyze(self, request: AnalysisRequest) -> dict[str, Any]:
        started = time.perf_counter()
        retry_count = 0
        for attempt in range(2):
            try:
                response = self.client.converse(
                    modelId=self.model_id,
                    system=[{"text": "You summarize only supplied synthetic payment facts. Return one JSON object, no markdown. "
                                     "It must contain case_id, state, issue_category, facts, missing_info, next_step, review_status. "
                                     "Cite only source_ids listed in allowed_source_ids. Never claim that money moved."}],
                    messages=[{"role": "user", "content": [{"text": json.dumps(request.model_dump(), separators=(",", ":"))}]}],
                    inferenceConfig={"maxTokens": self.max_output_tokens, "temperature": 0},
                )
                return self._parse_response(response, started, retry_count)
            except Exception as error:
                if attempt == 0 and self._is_transient(error):
                    retry_count = 1
                    continue
                raise
        raise RuntimeError("unreachable")

    def _parse_response(self, response: dict[str, Any], started: float, retry_count: int) -> dict[str, Any]:
        content = response.get("output", {}).get("message", {}).get("content", [])
        text = "".join(part.get("text", "") for part in content if isinstance(part, dict))
        raw = json.loads(text)
        if not isinstance(raw, dict):
            raise ValueError("Bedrock output must be a JSON object")
        usage = response.get("usage", {})
        required_usage = ("inputTokens", "outputTokens", "totalTokens")
        if any(key not in usage for key in required_usage):
            raise ValueError("Bedrock response did not include token usage")
        raw["source"] = "bedrock-converse"
        raw["model_run"] = {
            "provider": "amazon-bedrock", "model_id": self.model_id, "region": self.region,
            "prompt_version": self.prompt_version, "max_output_tokens": self.max_output_tokens,
            "input_tokens": usage["inputTokens"], "output_tokens": usage["outputTokens"],
            "total_tokens": usage["totalTokens"],
            "latency_ms": int((time.perf_counter() - started) * 1000), "retry_count": retry_count,
        }
        return raw

    def _is_transient(self, error: Exception) -> bool:
        response = getattr(error, "response", {})
        code = response.get("Error", {}).get("Code") if isinstance(response, dict) else None
        return code in self.transient_error_codes
