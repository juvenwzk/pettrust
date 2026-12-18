package com.pettrust.model;

public record Message(long id, String name, String phone, String content, String status, String createdAt) {
}