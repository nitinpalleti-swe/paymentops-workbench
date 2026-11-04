package com.paymentops.api;

import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.UUID;

@RestController
@RequestMapping("/api/cases/{caseId}/draft")
@CrossOrigin(origins = "http://localhost:5173")
class ApprovalController {
    private final ApprovalService service;
    ApprovalController(ApprovalService service) { this.service = service; }
    @GetMapping DraftResponse current(@RequestParam String tenantId, @PathVariable String caseId) {
        var draft = service.current(tenantId, caseId);
        if (draft == null) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "No draft for this tenant and case");
        return draft;
    }
    @PostMapping DraftResponse save(@RequestParam String tenantId, @PathVariable String caseId, @RequestBody DraftCommand body) { return service.save(tenantId, caseId, body); }
    @PostMapping("/approve") DraftResponse approve(@RequestParam String tenantId, @PathVariable String caseId, @RequestBody VersionCommand body) { return service.approve(tenantId, caseId, body); }
}

record DraftCommand(String note, Integer expectedVersion) {}
record VersionCommand(Integer expectedVersion) {}
record DraftResponse(UUID draftId, String tenantId, String caseId, String authorId, String note, int version, String reviewStatus, String reviewerId) {}

@Service
class ApprovalService {
    private final JdbcClient jdbc;
    private static final String REVIEWER = "synthetic-reviewer-001";
    ApprovalService(JdbcClient jdbc) { this.jdbc = jdbc; }

    @Transactional
    DraftResponse current(String tenant, String caseId) {
        if (tenant == null || tenant.isBlank()) throw bad("tenantId is required");
        return findForUpdate(tenant, caseId);
    }

    @Transactional
    DraftResponse save(String tenant, String caseId, DraftCommand body) {
        if (tenant == null || tenant.isBlank() || body.note() == null || body.note().isBlank() || body.note().length() > 2000) throw bad("tenantId and note are required");
        var existing = findForUpdate(tenant, caseId);
        if (existing == null) {
            if (body.expectedVersion() != null && body.expectedVersion() != 0) throw conflict("Draft version is stale");
            UUID id = UUID.randomUUID();
            jdbc.sql("INSERT INTO investigation_drafts (draft_id,tenant_id,case_id,author_id,note,version,review_status) VALUES (:id,:tenant,:caseId,:author,:note,1,'DRAFT')")
                .param("id", id).param("tenant", tenant).param("caseId", caseId).param("author", REVIEWER).param("note", body.note().trim()).update();
            return findForUpdate(tenant, caseId);
        }
        if (!existing.reviewStatus().equals("DRAFT") || body.expectedVersion() == null || existing.version() != body.expectedVersion()) throw conflict("Draft version is stale or approved");
        jdbc.sql("UPDATE investigation_drafts SET note=:note,version=version+1,updated_at=now() WHERE draft_id=:id").param("note",body.note().trim()).param("id",existing.draftId()).update();
        return findForUpdate(tenant, caseId);
    }

    @Transactional
    DraftResponse approve(String tenant, String caseId, VersionCommand body) {
        var draft = findForUpdate(tenant, caseId);
        if (draft == null) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Draft not found for this tenant and case");
        int expected = body.expectedVersion() == null ? -1 : body.expectedVersion();
        if (draft.reviewStatus().equals("APPROVED") && draft.version() == expected + 1) return draft;
        if (!draft.reviewStatus().equals("DRAFT") || draft.version() != expected) throw conflict("Draft version is stale or not approvable");
        jdbc.sql("UPDATE investigation_drafts SET review_status='APPROVED',version=version+1,updated_at=now() WHERE draft_id=:id").param("id",draft.draftId()).update();
        jdbc.sql("INSERT INTO investigation_approval_events (draft_id,tenant_id,case_id,reviewer_id,approved_version) VALUES (:id,:tenant,:caseId,:reviewer,:version)")
            .param("id",draft.draftId()).param("tenant",tenant).param("caseId",caseId).param("reviewer",REVIEWER).param("version",expected).update();
        return findForUpdate(tenant, caseId);
    }
    private DraftResponse findForUpdate(String tenant, String caseId) {
        return jdbc.sql("SELECT * FROM investigation_drafts WHERE tenant_id=:tenant AND case_id=:caseId FOR UPDATE").param("tenant",tenant).param("caseId",caseId)
            .query((r,n)->new DraftResponse(r.getObject("draft_id",UUID.class),r.getString("tenant_id"),r.getString("case_id"),r.getString("author_id"),r.getString("note"),r.getInt("version"),r.getString("review_status"),REVIEWER)).optional().orElse(null);
    }
    private ResponseStatusException bad(String message) { return new ResponseStatusException(HttpStatus.BAD_REQUEST,message); }
    private ResponseStatusException conflict(String message) { return new ResponseStatusException(HttpStatus.CONFLICT,message); }
}
