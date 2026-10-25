package com.paymentops.api;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import java.time.LocalDate;
import java.util.List;
import static com.paymentops.api.PolicyRetrievalModels.*;

@Service
class PolicyRetrievalService {
    private final PolicyRetrievalRepository repository;
    private final String model;
    private final int dimensions;
    private final RequestBudget budget;
    PolicyRetrievalService(PolicyRetrievalRepository repository, @Value("${policy.embedding.model:offline-hash-v1}") String model, @Value("${policy.embedding.dimensions:8}") int dimensions, RequestBudget budget) {
        this.repository = repository; this.model = model; this.dimensions = dimensions; this.budget = budget;
    }
    Response search(String tenantId, LocalDate asOf, String query, Strategy strategy, int limit) {
        repository.applyStatementTimeout(budget.remainingMillis());
        List<Evidence> results = !repository.hasKeywordEvidence(tenantId, asOf, query) ? List.of()
            : strategy == Strategy.keyword ? repository.keyword(tenantId, asOf, query, limit)
            : repository.vector(tenantId, asOf, OfflineQueryEmbedding.embed(model, dimensions, query), model, dimensions, limit);
        return new Response(strategy, true, model, dimensions, results);
    }
    boolean tenantExists(String tenantId) { repository.applyStatementTimeout(budget.remainingMillis()); return repository.tenantExists(tenantId); }

    List<Evidence> linkedPolicyEvidence(String tenantId, LocalDate asOf, List<String> policyIds) {
        repository.applyStatementTimeout(budget.remainingMillis()); return repository.linkedPolicyEvidence(tenantId, asOf, policyIds);
    }
}
