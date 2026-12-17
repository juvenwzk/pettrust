package com.pettrust.web;

import java.util.Map;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.pettrust.repo.AccountRepository;
import com.pettrust.service.AuthService;
import com.pettrust.support.Utils;

/** 账号：注册（自动登录）、登录、退出、当前用户，以及留言。 */
@RestController
@RequestMapping("/api")
public class AuthController {

    private final AuthService auth;
    private final AccountRepository accounts;

    public AuthController(AuthService auth, AccountRepository accounts) {
        this.auth = auth;
        this.accounts = accounts;
    }

    @PostMapping("/auth/register")
    public ResponseEntity<Map<String, Object>> register(@RequestBody(required = false) Map<String, Object> body) {
        return ResponseEntity.status(HttpStatus.CREATED).body(auth.register(body));
    }

    @PostMapping("/auth/login")
    public Map<String, Object> login(@RequestBody(required = false) Map<String, Object> body) {
        return auth.login(body);
    }

    @PostMapping("/auth/logout")
    public Map<String, Object> logout(@RequestHeader(value = "Authorization", required = false) String authorization) {
        auth.logout(authorization);
        return Utils.map("ok", true);
    }

    @GetMapping("/auth/me")
    public Map<String, Object> me(@RequestHeader(value = "Authorization", required = false) String authorization) {
        return AuthService.publicUser(auth.requireUser(authorization));
    }

    @PostMapping("/messages")
    public ResponseEntity<Map<String, Object>> message(@RequestBody(required = false) Map<String, Object> body) {
        String name = Utils.requireLen(Utils.str(body, "name", ""), 1, 20, "称呼");
        String phone = Utils.str(body, "phone", "");
        if (!phone.matches("^1[3-9]\\d{9}$")) {
            throw com.pettrust.support.ApiException.invalid("手机号格式不正确");
        }
        String content = Utils.requireLen(Utils.str(body, "content", ""), 5, 500, "留言内容");
        long id = accounts.createMessage(name, phone, content);
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(Utils.map("ok", true, "id", id, "message", "留言已收到，客服会在 2 小时内联系您"));
    }
}
