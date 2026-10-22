package com.paymentops.api;

import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

import static com.paymentops.api.AiReviewModels.*;
import static com.paymentops.api.CaseModels.*;
import static com.paymentops.api.PolicyRetrievalModels.Evidence;

@RestController
@RequestMapping("/api/cases")
@CrossOrigin(origins = "http://localhost:5173")
class AiReviewController {
    private final CaseRepository repository;
    private final AiReviewService reviewService;
    private final PolicyRetrievalService policyRetrievalService;

    AiReviewController(CaseRepository repository, AiReviewService reviewService, PolicyRetrievalService policyRetrievalService) {
        this.repository = repository;
        this.reviewService = reviewService;
        this.policyRetrievalService = policyRetrievalService;
    }

    @PostMapping("/{caseId}/analysis")
    @Transactional(readOnly = true, isolation = Isolation.REPEATABLE_READ)
    ReviewResponse analyze(@RequestParam String tenantId, @PathVariable String caseId) {
        if (tenantId == null || tenantId.isBlank()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "tenantId is required");
        }
        PaymentCase paymentCase = repository.find(tenantId, caseId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Case not found for this tenant"));
        List<PaymentEvent> events = repository.events(tenantId, caseId);
        List<Flag> flags = CaseRules.evaluate(paymentCase, events);
        List<Policy> policies = repository.policies(tenantId, caseId);
        List<Evidence> policyEvidence = policyRetrievalService.linkedPolicyEvidence(tenantId,
                paymentCase.observedAt().atZone(java.time.ZoneOffset.UTC).toLocalDate(),
                policies.stream().map(Policy::policyId).distinct().toList());
        if (events.isEmpty() && policyEvidence.isEmpty()) {
            return reviewService.insufficientEvidence(paymentCase.caseId(), "NO_EVENTS", List.of(),
                    List.of("Recorded event timeline", "Eligible policy evidence"));
        }
        return reviewService.review(toRequest(paymentCase, events, flags, policyEvidence));
    }

    static ReviewRequest toRequest(PaymentCase paymentCase, List<PaymentEvent> events, List<Flag> flags, List<Evidence> policyEvidence) {
        List<String> eventIds = events.stream().map(PaymentEvent::eventId).toList();
        List<String> policySourceIds = policyEvidence.stream().map(Evidence::sourceId).toList();
        List<String> baseSources = eventIds.isEmpty() ? policySourceIds : eventIds;
        Map<String, List<String>> policySources = policyEvidence.stream().collect(Collectors.groupingBy(
                evidence -> evidence.policyId() + "@" + evidence.policyVersion(),
                Collectors.mapping(Evidence::sourceId, Collectors.toList())));
        List<Fact> facts = new ArrayList<>();
        facts.add(new Fact("recorded_payment_status", paymentCase.paymentStatus(), baseSources));
        facts.add(new Fact("recorded_timeline", events.size() + " recorded event deliveries", baseSources));
        for (Flag flag : flags) {
            List<String> flagSources = new ArrayList<>(flag.eventIds());
            flagSources.addAll(policySources.getOrDefault(flag.policySourceId(), List.of()));
            if (!flagSources.isEmpty()) facts.add(new Fact("rule_flag_" + flag.code(), flag.explanation(), flagSources));
        }
        for (Evidence evidence : policyEvidence) {
            facts.add(new Fact("policy_excerpt_" + evidence.sourceId(), evidence.text(), List.of(evidence.sourceId())));
        }
        List<String> allowed = new ArrayList<>(eventIds);
        allowed.addAll(policySourceIds);
        String issueCategory = events.isEmpty() ? "NO_EVENTS"
                : policyEvidence.isEmpty() ? "NO_POLICY_EVIDENCE"
                : flags.isEmpty() ? "NO_RULE_FLAG" : flags.getFirst().code();
        return new ReviewRequest(paymentCase.caseId(), issueCategory, facts,
                new ArrayList<>(new LinkedHashSet<>(allowed)));
    }
}
