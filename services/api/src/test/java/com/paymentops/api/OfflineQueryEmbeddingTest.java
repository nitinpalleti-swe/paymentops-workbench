package com.paymentops.api;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class OfflineQueryEmbeddingTest {
    @Test
    void is_deterministic_and_dimension_bound() {
        String first = OfflineQueryEmbedding.embed("offline-hash-v1", 3, "duplicate notifications");
        assertEquals(first, OfflineQueryEmbedding.embed("offline-hash-v1", 3, "duplicate notifications"));
        assertEquals(3, first.substring(1, first.length() - 1).split(",").length);
        assertThrows(IllegalArgumentException.class, () -> OfflineQueryEmbedding.embed("offline-hash-v1", 0, "x"));
    }
}
