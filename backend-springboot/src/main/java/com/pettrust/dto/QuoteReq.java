package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import javax.validation.constraints.Max;
import javax.validation.constraints.Min;

/** 报价入参：与前端表单字段一一对应，缺省值与旧版 /api/quote 保持一致。 */
public class QuoteReq {

    private final String service;
    @JsonProperty("from_city")
    private final String fromCity;
    @JsonProperty("to_city")
    private final String toCity;

    @JsonProperty("weight_index")
    @Min(value = 0, message = "体重档位不正确")
    @Max(value = 3, message = "体重档位不正确")
    private final Integer weightIndex;

    private final Boolean urgent;
    private final String tier;

    @Min(value = 1, message = "天数需在 1-90 之间")
    @Max(value = 90, message = "天数需在 1-90 之间")
    private final Integer days;

    @Min(value = 1, message = "上门次数需在 1-60 之间")
    @Max(value = 60, message = "上门次数需在 1-60 之间")
    private final Integer times;

    @JsonProperty("pet_type")
    private final String petType;

    @JsonCreator
    public QuoteReq(@JsonProperty("service") String service,
                    @JsonProperty("from_city") String fromCity,
                    @JsonProperty("to_city") String toCity,
                    @JsonProperty("weight_index") Integer weightIndex,
                    @JsonProperty("urgent") Boolean urgent,
                    @JsonProperty("tier") String tier,
                    @JsonProperty("days") Integer days,
                    @JsonProperty("times") Integer times,
                    @JsonProperty("pet_type") String petType) {
        this.service = blank(service) ? "ride" : service;
        this.fromCity = blank(fromCity) ? "广州" : fromCity;
        this.toCity = blank(toCity) ? "长沙" : toCity;
        this.weightIndex = weightIndex == null ? 0 : weightIndex;
        this.urgent = urgent == null ? Boolean.FALSE : urgent;
        this.tier = blank(tier) ? "108" : tier;
        this.days = days == null ? 5 : days;
        this.times = times == null ? 6 : times;
        this.petType = blank(petType) ? "dog" : petType;
    }

    private static boolean blank(String s) {
        return s == null || s.trim().isEmpty();
    }

    public String service() { return service; }
    public String fromCity() { return fromCity; }
    public String toCity() { return toCity; }
    public Integer weightIndex() { return weightIndex; }
    public Boolean urgent() { return urgent; }
    public String tier() { return tier; }
    public Integer days() { return days; }
    public Integer times() { return times; }
    public String petType() { return petType; }
}