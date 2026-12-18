package com.pettrust.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

public record MessageStatusReq(
        @NotBlank(message = "请选择留言状态")
        @Pattern(regexp = "^(未处理|已处理)$", message = "留言状态只能是「未处理」或「已处理」")
        String status) {
}