package com.paymentops.api;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.time.Duration;
import java.util.List;

import static com.paymentops.api.AiReviewModels.*;

@Service
class AiReviewService {
    private final RestClient.Builder builder; private final String aiBaseUrl; private final int deadlineMs; private final RequestBudget budget;

    AiReviewService(RestClient.Builder builder, @Value("${paymentops.ai-base-url}") String aiBaseUrl,
                    @Value("${paymentops.ai-deadline-ms:750}") int deadlineMs, RequestBudget budget) {
        this.builder = builder; this.aiBaseUrl = aiBaseUrl; this.deadlineMs = deadlineMs; this.budget = budget;
    }
    private RestClient aiClient() {
        int remaining = (int) Math.min(deadlineMs, budget.remainingMillis());
        var requestFactory = new SimpleClientHttpRequestFactory();
        requestFactory.setConnectTimeout(Duration.ofMillis(remaining)); requestFactory.setReadTimeout(Duration.ofMillis(remaining));
        return builder.baseUrl(aiBaseUrl).requestFactory(requestFactory).build();
    }

    ReviewResponse review(ReviewRequest request) {
        if ("NO_POLICY_EVIDENCE".equals(request.issueCategory())) {
            return insufficientEvidence(request.caseId(), request.issueCategory(), request.facts(),
                    List.of("Eligible policy evidence"));
        }
        try {
            var response = aiClient().post().uri("/v1/analyze").body(request).retrieve().body(ReviewResponse.class);
            if (response == null) throw new RestClientException("AI service returned an empty response");
            return response;
        } catch (RestClientException ex) {
            return new ReviewResponse(request.caseId(), "provider_error", request.issueCategory(), List.of(),
                    List.of("Validated adapter response"),
                    "Keep the case in human review; do not infer an investigation outcome.", "required",
                    "spring-boundary", new BoundaryError("ai_boundary_unavailable", "AI boundary did not return before its deadline.", true));
        }
    }

    ReviewResponse insufficientEvidence(String caseId, String issueCategory, List<Fact> facts, List<String> missingInfo) {
        return new ReviewResponse(caseId, "insufficient_evidence", issueCategory, facts, missingInfo,
                "Keep the case in human review until the missing synthetic evidence is available.", "required",
                "spring-grounding", null);
    }
}
