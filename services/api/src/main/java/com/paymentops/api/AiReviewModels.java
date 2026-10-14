package com.paymentops.api;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

final class AiReviewModels {
    private AiReviewModels() {}

    record Fact(
            @JsonProperty("fact_id") String factId,
            String value,
            @JsonProperty("source_ids") List<String> sourceIds) {}

    record ReviewRequest(
            @JsonProperty("case_id") String caseId,
            @JsonProperty("issue_category") String issueCategory,
            List<Fact> facts,
            @JsonProperty("allowed_source_ids") List<String> allowedSourceIds) {}

    record BoundaryError(String code, String message, boolean retryable) {}

    record ReviewResponse(
            @JsonProperty("case_id") String caseId,
            String state,
            @JsonProperty("issue_category") String issueCategory,
            List<Fact> facts,
            @JsonProperty("missing_info") List<String> missingInfo,
            @JsonProperty("next_step") String nextStep,
            @JsonProperty("review_status") String reviewStatus,
            String source,
            BoundaryError error) {}
}
