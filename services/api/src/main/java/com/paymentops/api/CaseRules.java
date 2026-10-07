package com.paymentops.api;

import java.time.Duration;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import static com.paymentops.api.CaseModels.*;

/** Version 1 synthetic rules, evaluated against the recorded observation time. */
final class CaseRules {
    private CaseRules() {}

    static List<Flag> evaluate(PaymentCase c, List<PaymentEvent> events) {
        var flags = new ArrayList<Flag>();
        var capture = events.stream().filter(e -> e.eventType().equals("CAPTURED"))
            .min(java.util.Comparator.comparing(PaymentEvent::occurredAt));
        boolean settled = has(events, "SETTLED");
        boolean reversed = has(events, "REVERSED");
        if (capture.isPresent() && !settled && !reversed &&
                Duration.between(capture.get().occurredAt(), c.observedAt()).compareTo(Duration.ofHours(24)) > 0) {
            flags.add(new Flag("DELAYED_SETTLEMENT", "Capture is older than 24 hours at the observation time; no settlement or reversal is recorded.",
                "POL-DELAY@1", List.of(capture.get().eventId())));
        }
        Set<String> seen = new HashSet<>();
        Set<String> repeated = new HashSet<>();
        for (var e : events) if (!seen.add(e.providerEventId())) repeated.add(e.providerEventId());
        if (!repeated.isEmpty()) flags.add(new Flag("DUPLICATE_EVENT",
            "Repeated provider event IDs indicate duplicate delivery, not proven duplicate payment.", "POL-DUPLICATE@1",
            events.stream().filter(e -> repeated.contains(e.providerEventId())).map(PaymentEvent::eventId).toList()));
        if (reversed) flags.add(new Flag("REVERSAL_RECORDED", "A reversal event is present; funds availability is not established.",
            "POL-REVERSAL@1", ids(events, "REVERSED")));
        if (events.isEmpty()) flags.add(new Flag("NO_EVENTS", "No event evidence is recorded for this case.", "POL-MISSING@1", List.of()));
        if (capture.isPresent() && !has(events, "AUTHORIZED")) flags.add(new Flag("MISSING_AUTHORIZATION",
            "Capture exists without an authorization record in this timeline.", "POL-MISSING@1", ids(events, "CAPTURED")));
        if (capture.isEmpty() && (settled || reversed)) flags.add(new Flag("MISSING_CAPTURE",
            "Settlement or reversal exists without a capture record in this timeline.", "POL-MISSING@1",
            events.stream().filter(e -> Set.of("SETTLED", "REVERSED").contains(e.eventType())).map(PaymentEvent::eventId).toList()));
        return List.copyOf(flags);
    }

    private static boolean has(List<PaymentEvent> events, String type) {
        return events.stream().anyMatch(e -> e.eventType().equals(type));
    }
    private static List<String> ids(List<PaymentEvent> events, String type) {
        return events.stream().filter(e -> e.eventType().equals(type)).map(PaymentEvent::eventId).toList();
    }
}
