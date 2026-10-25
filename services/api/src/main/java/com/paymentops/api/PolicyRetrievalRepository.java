package com.paymentops.api;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;
import java.time.LocalDate;
import java.util.List;
import static com.paymentops.api.PolicyRetrievalModels.Evidence;

@Repository
class PolicyRetrievalRepository {
    private final JdbcClient jdbc;
    PolicyRetrievalRepository(JdbcClient jdbc) { this.jdbc = jdbc; }
    void applyStatementTimeout(long milliseconds) {
        jdbc.sql("SET LOCAL statement_timeout = " + Math.max(1, milliseconds)).update();
    }

    private static final String ELIGIBLE = """
        s.effective_date <= :asOf
        AND (s.tenant_scope = 'ALL' OR s.tenant_scope = :tenant)
        AND NOT EXISTS (
          SELECT 1 FROM policy_sections newer
          WHERE newer.policy_id = s.policy_id AND newer.effective_date <= :asOf
            AND (newer.tenant_scope = 'ALL' OR newer.tenant_scope = :tenant)
            AND newer.policy_version > s.policy_version
        )
        """;

    boolean tenantExists(String tenantId) {
        return jdbc.sql("SELECT EXISTS (SELECT 1 FROM tenants WHERE tenant_id = :tenant)")
            .param("tenant", tenantId).query(Boolean.class).single();
    }

    boolean hasKeywordEvidence(String tenantId, LocalDate asOf, String query) {
        return jdbc.sql("SELECT EXISTS (SELECT 1 FROM policy_sections s WHERE " + ELIGIBLE +
                        " AND to_tsvector('simple', s.chunk_text) @@ websearch_to_tsquery('simple', :query))")
            .param("tenant", tenantId).param("asOf", asOf).param("query", query).query(Boolean.class).single();
    }

    List<Evidence> keyword(String tenantId, LocalDate asOf, String query, int limit) {
        return jdbc.sql("""
            SELECT s.*, ts_rank_cd(to_tsvector('simple', s.chunk_text), websearch_to_tsquery('simple', :query)) AS score
            FROM policy_sections s
            WHERE
            """ + ELIGIBLE + """
              AND to_tsvector('simple', s.chunk_text) @@ websearch_to_tsquery('simple', :query)
            ORDER BY score DESC, s.section_id LIMIT :limit
            """).param("tenant", tenantId).param("asOf", asOf).param("query", query).param("limit", limit)
            .query((r, n) -> evidence(r.getString("section_id"), r.getString("policy_id"), r.getInt("policy_version"), r.getDate("effective_date").toLocalDate(), r.getString("tenant_scope"), r.getString("source_path"), r.getString("chunk_text"), r.getDouble("score"))).list();
    }

    List<Evidence> vector(String tenantId, LocalDate asOf, String vector, String model, int dimensions, int limit) {
        return jdbc.sql("""
            SELECT s.*, 1 - (e.embedding <=> CAST(:vector AS vector)) AS score
            FROM policy_sections s JOIN policy_embedding_cache e ON e.content_hash = s.content_hash AND e.embedding_model = s.embedding_model
            WHERE
            """ + ELIGIBLE + """
              AND s.embedding_model = :model AND s.embedding_dimensions = :dimensions
            ORDER BY e.embedding <=> CAST(:vector AS vector), s.section_id LIMIT :limit
            """).param("tenant", tenantId).param("asOf", asOf).param("vector", vector).param("model", model).param("dimensions", dimensions).param("limit", limit)
            .query((r, n) -> evidence(r.getString("section_id"), r.getString("policy_id"), r.getInt("policy_version"), r.getDate("effective_date").toLocalDate(), r.getString("tenant_scope"), r.getString("source_path"), r.getString("chunk_text"), r.getDouble("score"))).list();
    }

    List<Evidence> linkedPolicyEvidence(String tenantId, LocalDate asOf, List<String> policyIds) {
        if (policyIds.isEmpty()) return List.of();
        return jdbc.sql("""
            SELECT s.*, 1.0 AS score
            FROM policy_sections s
            WHERE
            """ + ELIGIBLE + """
              AND s.policy_id IN (:policyIds)
            ORDER BY s.policy_id, s.policy_version, s.section_id
            """).param("tenant", tenantId).param("asOf", asOf).param("policyIds", policyIds)
            .query((r, n) -> evidence(r.getString("section_id"), r.getString("policy_id"), r.getInt("policy_version"), r.getDate("effective_date").toLocalDate(), r.getString("tenant_scope"), r.getString("source_path"), r.getString("chunk_text"), r.getDouble("score"))).list();
    }

    private static Evidence evidence(String sourceId, String policyId, int version, LocalDate effectiveDate, String scope, String sourcePath, String text, double score) {
        return new Evidence(sourceId, policyId, version, effectiveDate, scope, sourcePath, text, score);
    }
}
