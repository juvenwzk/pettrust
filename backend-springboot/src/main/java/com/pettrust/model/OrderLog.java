package com.pettrust.model;

public record OrderLog(long id, String orderId, String action, String fromStatus,
                       String toStatus, String operator, String note, String createdAt) {
}