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
        var policies = List.of(new CaseModels.Policy("POL-DUPLICATE", 1, LocalDate.parse("2026-10-01"), "Duplicate", "Review"));

        var request = AiReviewController.toRequest(paymentCase, events, flags, policies);

        assertEquals("CASE-003", request.caseId());
        assertEquals("DUPLICATE_EVENT", request.issueCategory());
        assertTrue(request.allowedSourceIds().containsAll(List.of("EVT-003-A", "POL-DUPLICATE@1")));
        assertEquals(List.of("EVT-003-A", "POL-DUPLICATE@1"), request.facts().get(2).sourceIds());
    }
}
