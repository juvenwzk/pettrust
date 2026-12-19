package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Pattern;

public class MessageStatusReq {

    @NotBlank(message = "请选择留言状态")
    @Pattern(regexp = "^(未处理|已处理)$", message = "留言状态只能是「未处理」或「已处理」")
    private final String status;

    @JsonCreator
    public MessageStatusReq(@JsonProperty("status") String status) {
        this.status = status;
    }

    public String status() { return status; }
}