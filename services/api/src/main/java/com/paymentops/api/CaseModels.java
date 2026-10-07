package com.paymentops.api;

import java.time.Instant;
import java.time.LocalDate;
import java.util.List;

final class CaseModels {
    private CaseModels() {}

    record PaymentCase(String tenantId, String caseId, String title, long amountMinor,
                       String currency, String paymentStatus, Instant observedAt, String fixtureVersion) {}
    record PaymentEvent(String eventId, String providerEventId, String eventType,
                        Instant occurredAt, Instant receivedAt) {}
    record Policy(String policyId, int version, LocalDate effectiveDate, String title, String body) {}
    record Flag(String code, String explanation, String policySourceId, List<String> eventIds) {}
    record CaseDetail(PaymentCase paymentCase, List<PaymentEvent> events, List<Flag> flags,
                      List<Policy> policies) {}
}
