package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;

/** 报价入参：与前端表单字段一一对应，缺省值与旧版 /api/quote 保持一致。 */
public record QuoteReq(
        String service,
        @JsonProperty("from_city") String fromCity,
        @JsonProperty("to_city") String toCity,
        @JsonProperty("weight_index") @Min(value = 0, message = "体重档位不正确") @Max(value = 3, message = "体重档位不正确") Integer weightIndex,
        Boolean urgent,
        String tier,
        @Min(value = 1, message = "天数需在 1-90 之间") @Max(value = 90, message = "天数需在 1-90 之间") Integer days,
        @Min(value = 1, message = "上门次数需在 1-60 之间") @Max(value = 60, message = "上门次数需在 1-60 之间") Integer times,
        @JsonProperty("pet_type") String petType) {

    public QuoteReq {
        if (service == null || service.isBlank()) service = "ride";
        if (fromCity == null || fromCity.isBlank()) fromCity = "广州";
        if (toCity == null || toCity.isBlank()) toCity = "长沙";
        if (weightIndex == null) weightIndex = 0;
        if (urgent == null) urgent = false;
        if (tier == null || tier.isBlank()) tier = "108";
        if (days == null) days = 5;
        if (times == null) times = 6;
        if (petType == null || petType.isBlank()) petType = "dog";
    }
}