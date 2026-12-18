package com.pettrust.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record MessageReq(
        @NotBlank(message = "请填写称呼")
        @Size(min = 2, max = 20, message = "称呼请填写 2-20 个字")
        String name,

        @NotBlank(message = "请填写手机号")
        @Pattern(regexp = "^1[3-9]\\d{9}$", message = "请填写有效的 11 位手机号")
        String phone,

        @NotBlank(message = "请填写留言内容")
        @Size(min = 5, max = 500, message = "留言内容请填写 5-500 个字")
        String content) {
}