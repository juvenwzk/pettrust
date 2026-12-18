package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/** 下单入参。owner / phone 仍然校验格式，但服务端会以登录账号的昵称和手机号为准，防止冒名下单。 */
public record OrderCreateReq(
        @NotBlank(message = "请填写联系人")
        @Size(min = 2, max = 20, message = "联系人需为 2-20 个字")
        String owner,

        @NotBlank(message = "请填写手机号")
        @Pattern(regexp = "^1[3-9]\\d{9}$", message = "请填写有效的 11 位手机号")
        String phone,

        @NotBlank(message = "请选择服务类型")
        String service,

        @JsonProperty("pet_type")
        String petType,

        @NotBlank(message = "请填写宠物品种")
        @Size(max = 30, message = "宠物品种不能超过 30 个字")
        String breed,

        @NotNull(message = "请填写宠物体重")
        @DecimalMin(value = "0.5", message = "宠物体重需在 0.5-90 公斤之间")
        @DecimalMax(value = "90", message = "宠物体重需在 0.5-90 公斤之间")
        Double weight,

        @NotBlank(message = "请选择出发城市")
        @Size(max = 20, message = "城市名称不能超过 20 个字")
        @JsonProperty("from_city")
        String fromCity,

        @NotBlank(message = "请选择目的城市")
        @Size(max = 20, message = "城市名称不能超过 20 个字")
        @JsonProperty("to_city")
        String toCity,

        @NotBlank(message = "请选择接宠日期")
        @Pattern(regexp = "^\\d{4}-\\d{2}-\\d{2}$", message = "接宠日期格式应为 YYYY-MM-DD")
        String date,

        String vaccine,

        @Size(max = 500, message = "补充说明不能超过 500 个字")
        String note) {

    public OrderCreateReq {
        if (petType == null || petType.isBlank()) petType = "犬";
        if (vaccine == null) vaccine = "";
        if (note == null) note = "";
    }
}