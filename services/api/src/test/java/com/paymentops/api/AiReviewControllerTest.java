package com.paymentops.api;

import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class AiReviewControllerTest {
    @Test
    void maps_deterministic_case_evidence_to_source_cited_contract() {
        var paymentCase = new CaseModels.PaymentCase("TENANT-ALPHA", "CASE-003", "Duplicate delivery", 4200,
                "USD", "SETTLED", Instant.parse("2026-10-04T01:00:00Z"), "v1");
        var events = List.of(new CaseModels.PaymentEvent("EVT-003-A", "PROVIDER-77", "CAPTURED",
                Instant.parse("2026-10-02T10:00:00Z"), Instant.parse("2026-10-02T10:01:00Z")));
        var flags = List.of(new CaseModels.Flag("DUPLICATE_EVENT", "duplicate delivery", "POL-DUPLICATE@1", events.stream().map(CaseModels.PaymentEvent::eventId).toList()));
        var policyEvidence = List.of(new PolicyRetrievalModels.Evidence("POL-DUPLICATE@1#rule", "POL-DUPLICATE", 1,
                LocalDate.parse("2026-10-01"), "ALL", "fixtures/policies/v1/POL-DUPLICATE@1.md", "Review duplicate evidence.", 1.0));

        var request = AiReviewController.toRequest(paymentCase, events, flags, policyEvidence);

        assertEquals("CASE-003", request.caseId());
        assertEquals("DUPLICATE_EVENT", request.issueCategory());
        assertTrue(request.allowedSourceIds().containsAll(List.of("EVT-003-A", "POL-DUPLICATE@1#rule")));
        assertEquals(List.of("EVT-003-A", "POL-DUPLICATE@1#rule"), request.facts().get(2).sourceIds());
        assertEquals(List.of("POL-DUPLICATE@1#rule"), request.facts().get(3).sourceIds());
    }

    @Test
    void marks_case_with_events_but_no_eligible_policy_excerpt_as_insufficient() {
        var paymentCase = new CaseModels.PaymentCase("TENANT-ALPHA", "CASE-003", "Duplicate delivery", 4200,
                "USD", "SETTLED", Instant.parse("2026-10-04T01:00:00Z"), "v1");
        var events = List.of(new CaseModels.PaymentEvent("EVT-003-A", "PROVIDER-77", "CAPTURED",
                Instant.parse("2026-10-02T10:00:00Z"), Instant.parse("2026-10-02T10:01:00Z")));
        var flags = List.of(new CaseModels.Flag("DUPLICATE_EVENT", "duplicate delivery", "POL-DUPLICATE@1", List.of("EVT-003-A")));

        var request = AiReviewController.toRequest(paymentCase, events, flags, List.of());

        assertEquals("NO_POLICY_EVIDENCE", request.issueCategory());
        assertEquals(List.of("EVT-003-A"), request.allowedSourceIds());
        assertEquals(3, request.facts().size());
        assertEquals(List.of("EVT-003-A"), request.facts().get(2).sourceIds());
    }
}
