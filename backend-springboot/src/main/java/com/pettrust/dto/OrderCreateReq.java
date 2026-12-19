package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import javax.validation.constraints.DecimalMax;
import javax.validation.constraints.DecimalMin;
import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;
import javax.validation.constraints.Pattern;
import javax.validation.constraints.Size;

/** 下单入参。owner / phone 仍然校验格式，但服务端会以登录账号的昵称和手机号为准，防止冒名下单。 */
public class OrderCreateReq {

    @NotBlank(message = "请填写联系人")
    @Size(min = 2, max = 20, message = "联系人需为 2-20 个字")
    private final String owner;

    @NotBlank(message = "请填写手机号")
    @Pattern(regexp = "^1[3-9]\\d{9}$", message = "请填写有效的 11 位手机号")
    private final String phone;

    @NotBlank(message = "请选择服务类型")
    private final String service;

    @JsonProperty("pet_type")
    private final String petType;

    @NotBlank(message = "请填写宠物品种")
    @Size(max = 30, message = "宠物品种不能超过 30 个字")
    private final String breed;

    @NotNull(message = "请填写宠物体重")
    @DecimalMin(value = "0.5", message = "宠物体重需在 0.5-90 公斤之间")
    @DecimalMax(value = "90", message = "宠物体重需在 0.5-90 公斤之间")
    private final Double weight;

    @NotBlank(message = "请选择出发城市")
    @Size(max = 20, message = "城市名称不能超过 20 个字")
    @JsonProperty("from_city")
    private final String fromCity;

    @NotBlank(message = "请选择目的城市")
    @Size(max = 20, message = "城市名称不能超过 20 个字")
    @JsonProperty("to_city")
    private final String toCity;

    @NotBlank(message = "请选择接宠日期")
    @Pattern(regexp = "^\\d{4}-\\d{2}-\\d{2}$", message = "接宠日期格式应为 YYYY-MM-DD")
    private final String date;

    private final String vaccine;

    @Size(max = 500, message = "补充说明不能超过 500 个字")
    private final String note;

    @JsonCreator
    public OrderCreateReq(@JsonProperty("owner") String owner,
                          @JsonProperty("phone") String phone,
                          @JsonProperty("service") String service,
                          @JsonProperty("pet_type") String petType,
                          @JsonProperty("breed") String breed,
                          @JsonProperty("weight") Double weight,
                          @JsonProperty("from_city") String fromCity,
                          @JsonProperty("to_city") String toCity,
                          @JsonProperty("date") String date,
                          @JsonProperty("vaccine") String vaccine,
                          @JsonProperty("note") String note) {
        this.owner = owner;
        this.phone = phone;
        this.service = service;
        this.petType = (petType == null || petType.trim().isEmpty()) ? "犬" : petType;
        this.breed = breed;
        this.weight = weight;
        this.fromCity = fromCity;
        this.toCity = toCity;
        this.date = date;
        this.vaccine = vaccine == null ? "" : vaccine;
        this.note = note == null ? "" : note;
    }

    public String owner() { return owner; }
    public String phone() { return phone; }
    public String service() { return service; }
    public String petType() { return petType; }
    public String breed() { return breed; }
    public Double weight() { return weight; }
    public String fromCity() { return fromCity; }
    public String toCity() { return toCity; }
    public String date() { return date; }
    public String vaccine() { return vaccine; }
    public String note() { return note; }
}