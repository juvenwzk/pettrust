package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import javax.validation.constraints.NotBlank;

public class StatusReq {

    @NotBlank(message = "请选择目标状态")
    private final String status;

    @JsonCreator
    public StatusReq(@JsonProperty("status") String status) {
        this.status = status;
    }

    public String status() { return status; }
}