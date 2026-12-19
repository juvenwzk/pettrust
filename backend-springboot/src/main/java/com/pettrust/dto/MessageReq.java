package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Pattern;
import javax.validation.constraints.Size;

public class MessageReq {

    @NotBlank(message = "请填写称呼")
    @Size(min = 2, max = 20, message = "称呼请填写 2-20 个字")
    private final String name;

    @NotBlank(message = "请填写手机号")
    @Pattern(regexp = "^1[3-9]\\d{9}$", message = "请填写有效的 11 位手机号")
    private final String phone;

    @NotBlank(message = "请填写留言内容")
    @Size(min = 5, max = 500, message = "留言内容请填写 5-500 个字")
    private final String content;

    @JsonCreator
    public MessageReq(@JsonProperty("name") String name,
                      @JsonProperty("phone") String phone,
                      @JsonProperty("content") String content) {
        this.name = name;
        this.phone = phone;
        this.content = content;
    }

    public String name() { return name; }
    public String phone() { return phone; }
    public String content() { return content; }
}