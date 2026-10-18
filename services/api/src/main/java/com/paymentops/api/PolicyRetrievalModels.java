package com.paymentops.api;

import java.time.LocalDate;
import java.util.List;

final class PolicyRetrievalModels {
    enum Strategy { keyword, vector }

    record Evidence(String sourceId, String policyId, int policyVersion, LocalDate effectiveDate,
                    String tenantScope, String sourcePath, String text, double score) {}

    record Response(Strategy strategy, boolean offlineOnly, String embeddingModel,
                    int embeddingDimensions, List<Evidence> results) {}

    private PolicyRetrievalModels() {}
}
