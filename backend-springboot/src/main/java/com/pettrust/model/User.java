package com.pettrust.model;

public record User(long id, String username, String nickname, String phone,
                   String passwordHash, String role, String createdAt) {
}