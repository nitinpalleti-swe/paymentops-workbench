package com.paymentops.api;

import java.math.BigInteger;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

final class OfflineQueryEmbedding {
    private OfflineQueryEmbedding() {}

    static String embed(String model, int dimensions, String text) {
        if (dimensions < 1 || dimensions > 1024) throw new IllegalArgumentException("embedding dimensions must be 1-1024");
        double[] values = new double[dimensions];
        double squared = 0;
        for (int index = 0; index < dimensions; index++) {
            byte[] digest = sha256(model + ":" + index + ":" + text);
            double unit = new BigInteger(1, java.util.Arrays.copyOf(digest, 8)).doubleValue() / Math.pow(2, 64);
            values[index] = unit * 2 - 1;
            squared += values[index] * values[index];
        }
        double norm = Math.sqrt(squared);
        StringBuilder vector = new StringBuilder("[");
        for (int index = 0; index < dimensions; index++) {
            if (index > 0) vector.append(',');
            vector.append(String.format(java.util.Locale.ROOT, "%.8f", values[index] / norm));
        }
        return vector.append(']').toString();
    }

    private static byte[] sha256(String value) {
        try {
            return MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8));
        } catch (java.security.NoSuchAlgorithmException error) {
            throw new IllegalStateException("SHA-256 unavailable", error);
        }
    }
}
