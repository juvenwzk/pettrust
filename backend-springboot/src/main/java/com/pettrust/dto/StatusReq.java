package com.pettrust.dto;

import jakarta.validation.constraints.NotBlank;

public record StatusReq(@NotBlank(message = "请选择目标状态") String status) {
}