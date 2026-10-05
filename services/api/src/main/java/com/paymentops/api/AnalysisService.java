package com.paymentops.api;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import static com.paymentops.api.AnalysisModels.AnalysisRequest;
import static com.paymentops.api.AnalysisModels.AnalysisResponse;

@Service
class AnalysisService {
    private final RestClient aiClient;

    AnalysisService(RestClient.Builder builder, @Value("${paymentops.ai-base-url}") String aiBaseUrl) {
        this.aiClient = builder.baseUrl(aiBaseUrl).build();
    }

    AnalysisResponse analyze(AnalysisRequest request) {
        return aiClient.post()
                .uri("/v1/analyze")
                .body(request)
                .retrieve()
                .body(AnalysisResponse.class);
    }
}
