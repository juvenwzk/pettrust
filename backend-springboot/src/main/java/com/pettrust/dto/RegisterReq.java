package com.pettrust.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record RegisterReq(
        @NotBlank(message = "请填写用户名")
        @Pattern(regexp = "^[A-Za-z0-9_]{6,20}$", message = "用户名为 6-20 位字母、数字或下划线")
        String username,

        @NotBlank(message = "请填写昵称")
        @Size(min = 2, max = 12, message = "昵称请填写 2-12 个字")
        String nickname,

        @NotBlank(message = "请填写手机号")
        @Pattern(regexp = "^1[3-9]\\d{9}$", message = "请填写有效的 11 位手机号")
        String phone,

        @NotBlank(message = "请填写密码")
        @Pattern(regexp = "^[A-Za-z0-9_.@-]{6,20}$", message = "密码为 6-20 位字母、数字或 . _ @ -")
        String password) {
}