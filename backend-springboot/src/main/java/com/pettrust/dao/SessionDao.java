package com.pettrust.dao;

import com.pettrust.model.User;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@Repository
public class SessionDao {

    private final JdbcTemplate jdbc;

    public SessionDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void insert(String token, long userId, LocalDateTime expiresAt) {
        jdbc.update("INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
                token, userId, Timestamp.valueOf(expiresAt));
    }

    public Optional<User> findUserByToken(String token) {
        List<User> list = jdbc.query(
                "SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id "
                        + "WHERE s.token = ? AND s.expires_at > NOW()",
                UserDao.MAPPER, token);
        return list.stream().findFirst();
    }

    public void delete(String token) {
        jdbc.update("DELETE FROM sessions WHERE token = ?", token);
    }

    public void deleteExpired() {
        jdbc.update("DELETE FROM sessions WHERE expires_at <= NOW()");
    }
}