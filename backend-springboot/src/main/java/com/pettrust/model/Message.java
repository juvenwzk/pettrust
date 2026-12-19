package com.pettrust.model;

public class Message {
    private final long id;
    private final String name;
    private final String phone;
    private final String content;
    private final String status;
    private final String createdAt;

    public Message(long id, String name, String phone, String content, String status, String createdAt) {
        this.id = id;
        this.name = name;
        this.phone = phone;
        this.content = content;
        this.status = status;
        this.createdAt = createdAt;
    }

    public long id() { return id; }
    public String name() { return name; }
    public String phone() { return phone; }
    public String content() { return content; }
    public String status() { return status; }
    public String createdAt() { return createdAt; }
}