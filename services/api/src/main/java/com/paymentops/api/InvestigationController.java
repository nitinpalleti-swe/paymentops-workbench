package com.paymentops.api;

import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import static com.paymentops.api.AnalysisModels.AnalysisRequest;
import static com.paymentops.api.AnalysisModels.AnalysisResponse;

@RestController
@RequestMapping("/api/investigations")
@CrossOrigin(origins = "http://localhost:5173")
class InvestigationController {
    private final AnalysisService analysisService;

    InvestigationController(AnalysisService analysisService) {
        this.analysisService = analysisService;
    }

    @PostMapping("/analyze")
    ResponseEntity<AnalysisResponse> analyze(@Valid @RequestBody AnalysisRequest request) {
        return ResponseEntity.ok(analysisService.analyze(request));
    }
}
