package com.paymentops.api;

import org.junit.jupiter.api.Test;
import java.time.Instant;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;
import static com.paymentops.api.CaseModels.*;

class CaseRulesTest {
    private final Instant start = Instant.parse("2026-10-02T00:00:00Z");
    private PaymentCase payment(long ageSeconds) {
        return new PaymentCase("TENANT-TEST", "CASE-TEST", "Synthetic", 100, "USD", "CAPTURED",
            start.plusSeconds(ageSeconds), "test");
    }
    private PaymentEvent event(String id, String provider, String type) {
        return new PaymentEvent(id, provider, type, start, start);
    }
    private List<String> codes(PaymentCase c, List<PaymentEvent> events) {
        return CaseRules.evaluate(c, events).stream().map(Flag::code).toList();
    }

    @Test void delayIsStrictlyGreaterThan24HoursAndUsesObservationTime() {
        var events = List.of(event("a", "pa", "AUTHORIZED"), event("c", "pc", "CAPTURED"));
        assertTrue(codes(payment(86400), events).isEmpty());
        assertEquals(List.of("DELAYED_SETTLEMENT"), codes(payment(86401), events));
    }
    @Test void reversalSuppressesDelayButDoesNotHideMissingCapture() {
        assertEquals(List.of("REVERSAL_RECORDED"), codes(payment(172800), List.of(
            event("a", "pa", "AUTHORIZED"), event("c", "pc", "CAPTURED"), event("r", "pr", "REVERSED"))));
        assertEquals(List.of("REVERSAL_RECORDED", "MISSING_CAPTURE"), codes(payment(172800), List.of(event("r", "pr", "REVERSED"))));
    }
    @Test void duplicateUsesProviderIdentityAndRetainsBothEvidenceIds() {
        var flags = CaseRules.evaluate(payment(0), List.of(event("one", "same", "FAILED"), event("two", "same", "FAILED")));
        assertEquals(List.of("one", "two"), flags.getFirst().eventIds());
        assertEquals("DUPLICATE_EVENT", flags.getFirst().code());
        assertTrue(codes(payment(0), List.of(event("one", "p1", "FAILED"), event("two", "p2", "FAILED"))).isEmpty());
    }
    @Test void emptyTimelineIsEvidenceGap() {
        assertEquals(List.of("NO_EVENTS"), codes(payment(0), List.of()));
    }
}
