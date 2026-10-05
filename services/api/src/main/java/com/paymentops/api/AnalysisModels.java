package com.paymentops.api;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

import java.util.List;

final class AnalysisModels {
    private AnalysisModels() {
    }

    record AnalysisRequest(
            @NotBlank String caseId,
            @Min(0) long amountMinor,
            @NotBlank @Pattern(regexp = "[A-Za-z]{3}") String currency,
            @NotBlank String paymentStatus,
            String failureCode
    ) {
    }

    record AnalysisResponse(
            String caseId,
            String recommendation,
            String summary,
            List<String> evidence,
            String source
    ) {
    }
}
