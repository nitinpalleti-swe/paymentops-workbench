package com.paymentops.api;

import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import java.time.LocalDate;
import static com.paymentops.api.PolicyRetrievalModels.*;

@RestController
@RequestMapping("/api/policies")
@CrossOrigin(origins = "http://localhost:5173")
class PolicyRetrievalController {
    private final PolicyRetrievalService service;
    PolicyRetrievalController(PolicyRetrievalService service) { this.service = service; }
    @GetMapping("/search")
    @Transactional(readOnly = true)
    Response search(@RequestParam String tenantId, @RequestParam LocalDate asOf, @RequestParam String query, @RequestParam(defaultValue = "keyword") Strategy strategy, @RequestParam(defaultValue = "3") int limit) {
        if (tenantId.isBlank() || query.isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "tenantId and query are required");
        if (query.length() > 200 || limit < 1 || limit > 5) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "query or limit out of bounds");
        if (!service.tenantExists(tenantId)) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Unknown tenant");
        return service.search(tenantId, asOf, query, strategy, limit);
    }
}
