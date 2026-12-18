package com.pettrust.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record LoginReq(
        @NotBlank(message = "请填写用户名")
        @Size(max = 20, message = "用户名不能超过 20 个字符")
        String username,

        @NotBlank(message = "请填写密码")
        @Size(max = 64, message = "密码不能超过 64 个字符")
        String password) {
}