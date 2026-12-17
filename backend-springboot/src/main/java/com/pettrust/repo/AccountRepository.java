package com.pettrust.repo;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.jdbc.support.KeyHolder;
import org.springframework.stereotype.Repository;

import com.pettrust.support.Utils;

/** 账号 / 登录态 / 留言：三张小表放一起，避免类文件过于零碎。 */
@Repository
public class AccountRepository {

    private final JdbcTemplate jdbc;

    public AccountRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    // ---------------------------------------------------------------- 留言
    public long createMessage(String name, String phone, String content) {
        KeyHolder holder = new GeneratedKeyHolder();
        jdbc.update(con -> {
            var ps = con.prepareStatement(
                    "INSERT INTO messages (name, phone, content, created_at) VALUES (?,?,?,?)",
                    new String[]{"id"});
            ps.setString(1, name);
            ps.setString(2, phone);
            ps.setString(3, content);
            ps.setString(4, Utils.now());
            return ps;
        }, holder);
        Number key = holder.getKey();
        return key == null ? 0 : key.longValue();
    }

    public int countMessages() {
        Integer c = jdbc.queryForObject("SELECT COUNT(*) FROM messages", Integer.class);
        return c == null ? 0 : c;
    }

    // ---------------------------------------------------------------- 用户
    public int countUsers() {
        Integer c = jdbc.queryForObject("SELECT COUNT(*) FROM users", Integer.class);
        return c == null ? 0 : c;
    }

    public Map<String, Object> findByUsername(String username) {
        List<Map<String, Object>> rows = jdbc.queryForList("SELECT * FROM users WHERE username = ?", username);
        return rows.isEmpty() ? null : normalize(rows.get(0));
    }

    public Map<String, Object> createUser(String username, String nickname, String phone,
                                          String pwdHash, String salt) {
        KeyHolder holder = new GeneratedKeyHolder();
        jdbc.update(con -> {
            var ps = con.prepareStatement(
                    "INSERT INTO users (username, nickname, phone, pwd_hash, salt, created_at) VALUES (?,?,?,?,?,?)",
                    new String[]{"id"});
            ps.setString(1, username);
            ps.setString(2, nickname);
            ps.setString(3, phone);
            ps.setString(4, pwdHash);
            ps.setString(5, salt);
            ps.setString(6, Utils.now());
            return ps;
        }, holder);
        return findByUsername(username);
    }

    // ---------------------------------------------------------------- 登录态
    public void createSession(String token, long userId) {
        jdbc.update("INSERT INTO sessions (token, user_id, created_at) VALUES (?,?,?)",
                token, userId, Utils.now());
    }

    public void deleteSession(String token) {
        jdbc.update("DELETE FROM sessions WHERE token = ?", token);
    }

    public Map<String, Object> userByToken(String token) {
        if (token == null || token.isBlank()) {
            return null;
        }
        List<Map<String, Object>> rows = jdbc.queryForList(
                "SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ?", token);
        return rows.isEmpty() ? null : normalize(rows.get(0));
    }

    private Map<String, Object> normalize(Map<String, Object> row) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", ((Number) row.get("id")).longValue());
        m.put("username", row.get("username"));
        m.put("nickname", row.get("nickname"));
        m.put("phone", row.get("phone"));
        m.put("pwd_hash", row.get("pwd_hash"));
        m.put("salt", row.get("salt"));
        m.put("created_at", row.get("created_at"));
        return m;
    }
}
