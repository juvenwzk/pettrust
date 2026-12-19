package com.pettrust.model;

public class User {
    private final long id;
    private final String username;
    private final String nickname;
    private final String phone;
    private final String passwordHash;
    private final String role;
    private final String createdAt;

    public User(long id, String username, String nickname, String phone,
                String passwordHash, String role, String createdAt) {
        this.id = id;
        this.username = username;
        this.nickname = nickname;
        this.phone = phone;
        this.passwordHash = passwordHash;
        this.role = role;
        this.createdAt = createdAt;
    }

    public long id() { return id; }
    public String username() { return username; }
    public String nickname() { return nickname; }
    public String phone() { return phone; }
    public String passwordHash() { return passwordHash; }
    public String role() { return role; }
    public String createdAt() { return createdAt; }
}