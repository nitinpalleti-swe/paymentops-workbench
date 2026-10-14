package com.paymentops.api;

import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;

import static com.paymentops.api.AiReviewModels.*;
import static com.paymentops.api.CaseModels.*;

@RestController
@RequestMapping("/api/cases")
@CrossOrigin(origins = "http://localhost:5173")
class AiReviewController {
    private final CaseRepository repository;
    private final AiReviewService reviewService;

    AiReviewController(CaseRepository repository, AiReviewService reviewService) {
        this.repository = repository;
        this.reviewService = reviewService;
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
        return reviewService.review(toRequest(paymentCase, events, flags, policies));
    }

    static ReviewRequest toRequest(PaymentCase paymentCase, List<PaymentEvent> events, List<Flag> flags, List<Policy> policies) {
        List<String> eventIds = events.stream().map(PaymentEvent::eventId).toList();
        List<String> policyIds = policies.stream().map(policy -> policy.policyId() + "@" + policy.version()).toList();
        List<String> baseSources = eventIds.isEmpty() ? policyIds : eventIds;
        List<Fact> facts = new ArrayList<>();
        facts.add(new Fact("recorded_payment_status", paymentCase.paymentStatus(), baseSources));
        facts.add(new Fact("recorded_timeline", events.size() + " recorded event deliveries", baseSources));
        for (Flag flag : flags) {
            List<String> flagSources = new ArrayList<>(flag.eventIds());
            flagSources.add(flag.policySourceId());
            facts.add(new Fact("rule_flag_" + flag.code(), flag.explanation(), flagSources));
        }
        List<String> allowed = new ArrayList<>(eventIds);
        allowed.addAll(policyIds);
        return new ReviewRequest(paymentCase.caseId(), events.isEmpty() ? "NO_EVENTS" :
                (flags.isEmpty() ? "NO_RULE_FLAG" : flags.getFirst().code()), facts,
                new ArrayList<>(new LinkedHashSet<>(allowed)));
    }
}
