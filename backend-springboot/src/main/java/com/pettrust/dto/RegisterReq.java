package com.pettrust.dto;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Pattern;
import javax.validation.constraints.Size;

public class RegisterReq {

    @NotBlank(message = "请填写用户名")
    @Pattern(regexp = "^[A-Za-z0-9_]{6,20}$", message = "用户名为 6-20 位字母、数字或下划线")
    private final String username;

    @NotBlank(message = "请填写昵称")
    @Size(min = 2, max = 12, message = "昵称请填写 2-12 个字")
    private final String nickname;

    @NotBlank(message = "请填写手机号")
    @Pattern(regexp = "^1[3-9]\\d{9}$", message = "请填写有效的 11 位手机号")
    private final String phone;

    @NotBlank(message = "请填写密码")
    @Pattern(regexp = "^[A-Za-z0-9_.@-]{6,20}$", message = "密码为 6-20 位字母、数字或 . _ @ -")
    private final String password;

    @JsonCreator
    public RegisterReq(@JsonProperty("username") String username,
                       @JsonProperty("nickname") String nickname,
                       @JsonProperty("phone") String phone,
                       @JsonProperty("password") String password) {
        this.username = username;
        this.nickname = nickname;
        this.phone = phone;
        this.password = password;
    }

    public String username() { return username; }
    public String nickname() { return nickname; }
    public String phone() { return phone; }
    public String password() { return password; }
}