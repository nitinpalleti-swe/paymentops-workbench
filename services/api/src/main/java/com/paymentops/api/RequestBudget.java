package com.paymentops.api;

import jakarta.servlet.FilterChain;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.server.ResponseStatusException;
import java.io.IOException;
import java.util.UUID;
import java.util.Map;

@Component
class RequestBudgetFilter extends OncePerRequestFilter {
    private final long budgetMs;
    RequestBudgetFilter(@Value("${paymentops.request-deadline-ms:1200}") long budgetMs) { this.budgetMs = budgetMs; }
    @Override protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain chain) throws jakarta.servlet.ServletException, IOException {
        request.setAttribute("paymentops.requestId", UUID.randomUUID().toString());
        request.setAttribute("paymentops.deadlineNanos", System.nanoTime() + budgetMs * 1_000_000L);
        try { chain.doFilter(request, response); }
        finally { response.setHeader("X-Request-Id", (String) request.getAttribute("paymentops.requestId")); }
    }
}

@Component
class RequestBudget {
    long remainingMillis() {
        var attributes = RequestContextHolder.getRequestAttributes();
        if (!(attributes instanceof ServletRequestAttributes servlet)) return 750;
        Object deadline = servlet.getRequest().getAttribute("paymentops.deadlineNanos");
        if (!(deadline instanceof Long nanos)) return 750;
        long remaining = (nanos - System.nanoTime()) / 1_000_000L;
        if (remaining <= 0) throw new ResponseStatusException(HttpStatus.GATEWAY_TIMEOUT, "Request deadline exceeded");
        return remaining;
    }
}

@org.springframework.web.bind.annotation.RestControllerAdvice
class FailureAdvice {
    @org.springframework.web.bind.annotation.ExceptionHandler(ResponseStatusException.class)
    org.springframework.http.ResponseEntity<Map<String, Object>> rejected(ResponseStatusException error) {
        var request = ((ServletRequestAttributes) RequestContextHolder.currentRequestAttributes()).getRequest();
        boolean deadline = error.getStatusCode() == HttpStatus.GATEWAY_TIMEOUT;
        return org.springframework.http.ResponseEntity.status(error.getStatusCode()).body(Map.of(
                "request_id", request.getAttribute("paymentops.requestId"),
                "code", deadline ? "request_deadline_exceeded" : "request_rejected",
                "message", error.getReason(), "retryable", deadline));
    }
    @org.springframework.web.bind.annotation.ExceptionHandler(org.springframework.dao.DataAccessException.class)
    org.springframework.http.ResponseEntity<Map<String, Object>> database(org.springframework.dao.DataAccessException error) {
        var request = ((ServletRequestAttributes) RequestContextHolder.currentRequestAttributes()).getRequest();
        return org.springframework.http.ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(Map.of(
                "request_id", request.getAttribute("paymentops.requestId"),
                "code", "database_unavailable",
                "message", "Database operation failed; no approval was completed.", "retryable", true));
    }
}
