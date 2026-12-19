package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Size;

public class LoginReq {

    @NotBlank(message = "请填写用户名")
    @Size(max = 20, message = "用户名不能超过 20 个字符")
    private final String username;

    @NotBlank(message = "请填写密码")
    @Size(max = 64, message = "密码不能超过 64 个字符")
    private final String password;

    @JsonCreator
    public LoginReq(@JsonProperty("username") String username,
                    @JsonProperty("password") String password) {
        this.username = username;
        this.password = password;
    }

    public String username() { return username; }
    public String password() { return password; }
}