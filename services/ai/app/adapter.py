"""Provider-neutral adapter seam. It is intentionally not an agent framework."""

from typing import Any, Protocol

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
                "review_status": "required", "source": "deterministic-mock", "error": None,
            }
        return {
            "case_id": request.case_id, "state": "success", "issue_category": request.issue_category,
            "facts": request.facts, "missing_info": [],
            "next_step": "Human reviewer should assess the cited synthetic facts and policy context.",
            "review_status": "required", "source": "deterministic-mock", "error": None,
        }
