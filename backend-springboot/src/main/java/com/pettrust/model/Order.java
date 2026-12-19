package com.pettrust.model;

public class Order {
    private final String id;
    private final String owner;
    private final String phone;
    private final Long userId;
    private final String serviceKey;
    private final String serviceName;
    private final String petType;
    private final String breed;
    private final double weight;
    private final String fromCity;
    private final String toCity;
    private final String date;
    private final String status;
    private final int price;
    private final String vaccine;
    private final String note;
    private final String createdAt;

    public Order(String id, String owner, String phone, Long userId,
                 String serviceKey, String serviceName, String petType, String breed,
                 double weight, String fromCity, String toCity, String date,
                 String status, int price, String vaccine, String note, String createdAt) {
        this.id = id;
        this.owner = owner;
        this.phone = phone;
        this.userId = userId;
        this.serviceKey = serviceKey;
        this.serviceName = serviceName;
        this.petType = petType;
        this.breed = breed;
        this.weight = weight;
        this.fromCity = fromCity;
        this.toCity = toCity;
        this.date = date;
        this.status = status;
        this.price = price;
        this.vaccine = vaccine;
        this.note = note;
        this.createdAt = createdAt;
    }

    public String id() { return id; }
    public String owner() { return owner; }
    public String phone() { return phone; }
    public Long userId() { return userId; }
    public String serviceKey() { return serviceKey; }
    public String serviceName() { return serviceName; }
    public String petType() { return petType; }
    public String breed() { return breed; }
    public double weight() { return weight; }
    public String fromCity() { return fromCity; }
    public String toCity() { return toCity; }
    public String date() { return date; }
    public String status() { return status; }
    public int price() { return price; }
    public String vaccine() { return vaccine; }
    public String note() { return note; }
    public String createdAt() { return createdAt; }
}