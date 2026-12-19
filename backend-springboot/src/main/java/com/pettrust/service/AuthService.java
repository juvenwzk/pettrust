package com.pettrust.service;

import com.pettrust.common.ApiException;
import com.pettrust.dao.SessionDao;
import com.pettrust.dao.UserDao;
import com.pettrust.dto.LoginReq;
import com.pettrust.dto.RegisterReq;
import com.pettrust.model.User;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/**
 * 账号与登录态：密码使用 BCrypt 加盐哈希；登录成功后发放 32 位随机 token（存 sessions 表，7 天过期）。
 */
@Service
public class AuthService {

    private static final char[] HEX = "0123456789abcdef".toCharArray();

    private final UserDao userDao;
    private final SessionDao sessionDao;
    private final PasswordEncoder passwordEncoder;
    private final LoginAttemptService attempts;
    private final int sessionDays;
    private final SecureRandom random = new SecureRandom();

    public AuthService(UserDao userDao, SessionDao sessionDao, PasswordEncoder passwordEncoder,
                       LoginAttemptService attempts,
                       @Value("${pettrust.session-days:7}") int sessionDays) {
        this.userDao = userDao;
        this.sessionDao = sessionDao;
        this.passwordEncoder = passwordEncoder;
        this.attempts = attempts;
        this.sessionDays = sessionDays;
    }

    private static boolean blank(String s) {
        return s == null || s.trim().isEmpty();
    }

    private static String toHex(byte[] bytes) {
        char[] out = new char[bytes.length * 2];
        for (int i = 0; i < bytes.length; i++) {
            int v = bytes[i] & 0xFF;
            out[i * 2] = HEX[v >>> 4];
            out[i * 2 + 1] = HEX[v & 0x0F];
        }
        return new String(out);
    }

    public Map<String, Object> register(RegisterReq req) {
        String username = req.username().trim();
        if (userDao.existsByUsername(username)) {
            throw new ApiException(409, "这个用户名已经被注册了");
        }
        long id;
        try {
            id = userDao.insert(username, req.nickname().trim(), req.phone().trim(),
                    passwordEncoder.encode(req.password()), "USER");
        } catch (DuplicateKeyException e) {
            throw new ApiException(409, "这个用户名已经被注册了");
        }
        User user = userDao.findById(id).orElseThrow(() -> new ApiException(500, "注册失败，请稍后再试"));
        String token = issueToken(user.id());
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("token", token);
        result.put("user", publicUser(user));
        return result;
    }

    public Map<String, Object> login(LoginReq req) {
        String username = req.username().trim();
        if (attempts.isBlocked(username)) {
            throw new ApiException(429, "登录失败次数过多，请 10 分钟后再试");
        }
        User user = userDao.findByUsername(username).orElse(null);
        if (user == null || !passwordEncoder.matches(req.password(), user.passwordHash())) {
            attempts.recordFailure(username);
            throw new ApiException(401, "用户名或密码不正确");
        }
        attempts.clear(username);
        String token = issueToken(user.id());
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("token", token);
        result.put("user", publicUser(user));
        return result;
    }

    public void logout(String token) {
        if (!blank(token)) {
            sessionDao.delete(token);
        }
    }

    public Optional<User> sessionUser(String token) {
        if (blank(token)) {
            return Optional.empty();
        }
        return sessionDao.findUserByToken(token);
    }

    public String issueToken(long userId) {
        byte[] bytes = new byte[16];
        random.nextBytes(bytes);
        String token = toHex(bytes);
        sessionDao.deleteExpired();
        sessionDao.insert(token, userId, LocalDateTime.now().plusDays(sessionDays));
        return token;
    }

    public Map<String, Object> publicUser(User u) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", u.id());
        m.put("username", u.username());
        m.put("nickname", u.nickname());
        m.put("phone", u.phone());
        m.put("role", u.role());
        return m;
    }
}