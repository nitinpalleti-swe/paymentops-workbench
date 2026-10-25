package com.paymentops.api;

import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;
import org.springframework.web.server.ResponseStatusException;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class RequestBudgetTest {
    @Test
    void expired_budget_becomes_gateway_timeout() {
        var request = new MockHttpServletRequest();
        request.setAttribute("paymentops.deadlineNanos", System.nanoTime() - 1);
        RequestContextHolder.setRequestAttributes(new ServletRequestAttributes(request));
        try {
            var error = assertThrows(ResponseStatusException.class, () -> new RequestBudget().remainingMillis());
            assertEquals(HttpStatus.GATEWAY_TIMEOUT, error.getStatusCode());
        } finally {
            RequestContextHolder.resetRequestAttributes();
        }
    }
}
