package com.pettrust.model;

public record Order(String id, String owner, String phone, Long userId,
                    String serviceKey, String serviceName, String petType, String breed,
                    double weight, String fromCity, String toCity, String date,
                    String status, int price, String vaccine, String note, String createdAt) {
}