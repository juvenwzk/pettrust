package com.pettrust.service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.util.LinkedHashMap;
import java.util.Map;

import org.springframework.stereotype.Service;

import com.pettrust.repo.AccountRepository;
import com.pettrust.support.ApiException;
import com.pettrust.support.Utils;

/** 账号与登录态：加盐 SHA-256（课程作业够用，生产建议 bcrypt）。 */
@Service
public class AuthService {

    private static final SecureRandom RANDOM = new SecureRandom();

    private final AccountRepository accounts;

    public AuthService(AccountRepository accounts) {
        this.accounts = accounts;
    }

    public static String randomHex(int bytes) {
        byte[] buf = new byte[bytes];
        RANDOM.nextBytes(buf);
        StringBuilder sb = new StringBuilder(bytes * 2);
        for (byte b : buf) {
            sb.append(String.format("%02x", b));
        }
        return sb.toString();
    }

    public static String hash(String password, String salt) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] digest = md.digest((salt + password).getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(64);
            for (byte b : digest) {
                sb.append(String.format("%02x", b));
            }
            return sb.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 不可用", e);
        }
    }

    /** 从 Authorization: Bearer xxx 里取 token */
    public static String tokenOf(String authorization) {
        if (authorization == null) {
            return "";
        }
        String v = authorization.trim();
        if (v.toLowerCase().startsWith("bearer ")) {
            return v.substring(7).trim();
        }
        return "";
    }

    /** 取当前登录用户，未登录/失效抛 401 */
    public Map<String, Object> requireUser(String authorization) {
        Map<String, Object> user = accounts.userByToken(tokenOf(authorization));
        if (user == null) {
            throw ApiException.unauthorized("登录状态已失效，请重新登录");
        }
        return user;
    }

    public static Map<String, Object> publicUser(Map<String, Object> row) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", row.get("id"));
        m.put("username", row.get("username"));
        m.put("nickname", row.get("nickname"));
        m.put("phone", row.get("phone"));
        return m;
    }

    public Map<String, Object> register(Map<String, Object> body) {
        String username = Utils.str(body, "username", "");
        if (!username.matches("^[A-Za-z0-9_]{6,20}$")) {
            throw ApiException.invalid("用户名需要 6-20 位字母、数字或下划线");
        }
        String nickname = Utils.requireLen(Utils.str(body, "nickname", ""), 2, 12, "昵称");
        String phone = Utils.str(body, "phone", "");
        if (!phone.matches("^1[3-9]\\d{9}$")) {
            throw ApiException.invalid("手机号格式不正确");
        }
        String password = Utils.str(body, "password", "");
        if (!password.matches("^[A-Za-z0-9_.@-]{6,20}$")) {
            throw ApiException.invalid("密码需要 6-20 位，只能包含字母、数字和 _ . @ -");
        }
        if (accounts.findByUsername(username) != null) {
            throw ApiException.conflict("这个用户名已经被注册了");
        }
        String salt = randomHex(8);
        Map<String, Object> row = accounts.createUser(username, nickname, phone, hash(password, salt), salt);
        String token = randomHex(16);
        accounts.createSession(token, ((Number) row.get("id")).longValue());

        Map<String, Object> out = new LinkedHashMap<>();
        out.put("token", token);
        out.put("user", publicUser(row));
        return out;
    }

    public Map<String, Object> login(Map<String, Object> body) {
        String username = Utils.str(body, "username", "");
        String password = Utils.str(body, "password", "");
        Map<String, Object> row = accounts.findByUsername(username);
        if (row == null || !hash(password, String.valueOf(row.get("salt"))).equals(row.get("pwd_hash"))) {
            throw ApiException.unauthorized("用户名或密码不正确");
        }
        String token = randomHex(16);
        accounts.createSession(token, ((Number) row.get("id")).longValue());

        Map<String, Object> out = new LinkedHashMap<>();
        out.put("token", token);
        out.put("user", publicUser(row));
        return out;
    }

    public void logout(String authorization) {
        accounts.deleteSession(tokenOf(authorization));
    }
}
