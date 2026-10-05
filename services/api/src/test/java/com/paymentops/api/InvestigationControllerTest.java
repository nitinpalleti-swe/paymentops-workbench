package com.paymentops.api;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.util.List;

import static com.paymentops.api.AnalysisModels.AnalysisResponse;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(InvestigationController.class)
class InvestigationControllerTest {
    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private AnalysisService analysisService;

    @Test
    void forwardsAValidSyntheticCase() throws Exception {
        when(analysisService.analyze(any())).thenReturn(new AnalysisResponse(
                "CASE-DEMO-001",
                "RETRY_LATER",
                "Synthetic timeout case; retry after the processor recovers.",
                List.of("payment_status=FAILED", "failure_code=PROCESSOR_TIMEOUT"),
                "deterministic-mock"
        ));

        mockMvc.perform(post("/api/investigations/analyze")
                        .contentType("application/json")
                        .content("""
                                {
                                  "caseId": "CASE-DEMO-001",
                                  "amountMinor": 12500,
                                  "currency": "USD",
                                  "paymentStatus": "FAILED",
                                  "failureCode": "PROCESSOR_TIMEOUT"
                                }
                                """))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.recommendation").value("RETRY_LATER"))
                .andExpect(jsonPath("$.source").value("deterministic-mock"));
    }

    @Test
    void rejectsAnInvalidCurrencyBeforeCallingAi() throws Exception {
        mockMvc.perform(post("/api/investigations/analyze")
                        .contentType("application/json")
                        .content("""
                                {
                                  "caseId": "CASE-DEMO-001",
                                  "amountMinor": 12500,
                                  "currency": "US",
                                  "paymentStatus": "FAILED"
                                }
                                """))
                .andExpect(status().isBadRequest());
    }
}
