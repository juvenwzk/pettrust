package com.pettrust.model;

public class OrderLog {
    private final long id;
    private final String orderId;
    private final String action;
    private final String fromStatus;
    private final String toStatus;
    private final String operator;
    private final String note;
    private final String createdAt;

    public OrderLog(long id, String orderId, String action, String fromStatus,
                    String toStatus, String operator, String note, String createdAt) {
        this.id = id;
        this.orderId = orderId;
        this.action = action;
        this.fromStatus = fromStatus;
        this.toStatus = toStatus;
        this.operator = operator;
        this.note = note;
        this.createdAt = createdAt;
    }

    public long id() { return id; }
    public String orderId() { return orderId; }
    public String action() { return action; }
    public String fromStatus() { return fromStatus; }
    public String toStatus() { return toStatus; }
    public String operator() { return operator; }
    public String note() { return note; }
    public String createdAt() { return createdAt; }
}