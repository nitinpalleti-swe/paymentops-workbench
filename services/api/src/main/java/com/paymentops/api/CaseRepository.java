package com.paymentops.api;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;
import java.util.List;
import java.util.Optional;
import static com.paymentops.api.CaseModels.*;

@Repository
class CaseRepository {
    private final JdbcClient jdbc;

    CaseRepository(JdbcClient jdbc) { this.jdbc = jdbc; }

    private static final RowMapper<PaymentCase> CASE = (r, n) -> new PaymentCase(
        r.getString("tenant_id"), r.getString("case_id"), r.getString("title"),
        r.getLong("amount_minor"), r.getString("currency"), r.getString("payment_status"),
        r.getTimestamp("observed_at").toInstant(), r.getString("fixture_version"));

    List<PaymentCase> list(String tenantId) {
        return jdbc.sql("SELECT * FROM payment_cases WHERE tenant_id = :tenant ORDER BY case_id")
            .param("tenant", tenantId).query(CASE).list();
    }

    Optional<PaymentCase> find(String tenantId, String caseId) {
        return jdbc.sql("SELECT * FROM payment_cases WHERE tenant_id = :tenant AND case_id = :id")
            .param("tenant", tenantId).param("id", caseId).query(CASE).optional();
    }

    List<PaymentEvent> events(String tenantId, String caseId) {
        return jdbc.sql("""
            SELECT * FROM payment_events WHERE tenant_id = :tenant AND case_id = :id
            ORDER BY occurred_at, received_at, event_id
            """).param("tenant", tenantId).param("id", caseId).query((r, n) -> new PaymentEvent(
                r.getString("event_id"), r.getString("provider_event_id"), r.getString("event_type"),
                r.getTimestamp("occurred_at").toInstant(), r.getTimestamp("received_at").toInstant())).list();
    }

    List<Policy> policies(String tenantId, String caseId) {
        return jdbc.sql("""
            SELECT p.* FROM policies p JOIN case_policies cp
              ON p.policy_id = cp.policy_id AND p.version = cp.policy_version
            JOIN payment_cases c ON c.tenant_id = cp.tenant_id AND c.case_id = cp.case_id
            WHERE cp.tenant_id = :tenant AND cp.case_id = :id
              AND p.effective_date <= (c.observed_at AT TIME ZONE 'UTC')::date
            ORDER BY p.policy_id, p.version
            """).param("tenant", tenantId).param("id", caseId).query((r, n) -> new Policy(
                r.getString("policy_id"), r.getInt("version"), r.getDate("effective_date").toLocalDate(),
                r.getString("title"), r.getString("body"))).list();
    }
}
