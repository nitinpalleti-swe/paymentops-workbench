package com.paymentops.api;

import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Isolation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import java.util.List;
import static com.paymentops.api.CaseModels.*;

@RestController
@RequestMapping("/api/cases")
@CrossOrigin(origins = "http://localhost:5173")
class CaseController {
    private final CaseRepository repository;
    CaseController(CaseRepository repository) { this.repository = repository; }

    @GetMapping
    List<PaymentCase> list(@RequestParam String tenantId) {
        validateTenant(tenantId);
        return repository.list(tenantId);
    }

    @GetMapping("/{caseId}")
    @Transactional(readOnly = true, isolation = Isolation.REPEATABLE_READ)
    public CaseDetail detail(@RequestParam String tenantId, @PathVariable String caseId) {
        validateTenant(tenantId);
        var c = repository.find(tenantId, caseId)
            .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Case not found for this tenant"));
        var events = repository.events(tenantId, caseId);
        return new CaseDetail(c, events, CaseRules.evaluate(c, events), repository.policies(tenantId, caseId));
    }

    private void validateTenant(String tenantId) {
        if (tenantId.isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "tenantId is required");
    }
}
