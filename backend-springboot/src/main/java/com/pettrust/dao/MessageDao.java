package com.pettrust.dao;

import com.pettrust.model.Message;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.support.GeneratedKeyHolder;
import org.springframework.jdbc.support.KeyHolder;
import org.springframework.stereotype.Repository;

import java.sql.PreparedStatement;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class MessageDao {

    private static final RowMapper<Message> MAPPER = (rs, i) -> new Message(
            rs.getLong("id"),
            rs.getString("name"),
            rs.getString("phone"),
            rs.getString("content"),
            rs.getString("status"),
            rs.getString("created_at"));

    private final JdbcTemplate jdbc;

    public MessageDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public long insert(String name, String phone, String content) {
        KeyHolder keyHolder = new GeneratedKeyHolder();
        jdbc.update(con -> {
            PreparedStatement ps = con.prepareStatement(
                    "INSERT INTO messages (name, phone, content) VALUES (?, ?, ?)",
                    Statement.RETURN_GENERATED_KEYS);
            ps.setString(1, name);
            ps.setString(2, phone);
            ps.setString(3, content);
            return ps;
        }, keyHolder);
        Number key = keyHolder.getKey();
        if (key == null) {
            throw new IllegalStateException("创建留言失败：未返回主键");
        }
        return key.longValue();
    }

    public long countAll() {
        Long c = jdbc.queryForObject("SELECT COUNT(*) FROM messages", Long.class);
        return c == null ? 0 : c;
    }

    public long countPending() {
        Long c = jdbc.queryForObject("SELECT COUNT(*) FROM messages WHERE status = '未处理'", Long.class);
        return c == null ? 0 : c;
    }

    public long count(String keyword) {
        StringBuilder sql = new StringBuilder("SELECT COUNT(*) FROM messages");
        List<Object> args = new ArrayList<>();
        if (keyword != null && !keyword.trim().isEmpty()) {
            sql.append(" WHERE (name LIKE ? OR phone LIKE ? OR content LIKE ?)");
            String like = "%" + keyword.trim() + "%";
            args.add(like);
            args.add(like);
            args.add(like);
        }
        Long c = jdbc.queryForObject(sql.toString(), Long.class, args.toArray());
        return c == null ? 0 : c;
    }

    public List<Message> search(String keyword, int limit, int offset) {
        StringBuilder sql = new StringBuilder("SELECT * FROM messages");
        List<Object> args = new ArrayList<>();
        if (keyword != null && !keyword.trim().isEmpty()) {
            sql.append(" WHERE (name LIKE ? OR phone LIKE ? OR content LIKE ?)");
            String like = "%" + keyword.trim() + "%";
            args.add(like);
            args.add(like);
            args.add(like);
        }
        sql.append(" ORDER BY id DESC LIMIT ? OFFSET ?");
        args.add(limit);
        args.add(offset);
        return jdbc.query(sql.toString(), MAPPER, args.toArray());
    }

    public Optional<Message> findById(long id) {
        List<Message> list = jdbc.query("SELECT * FROM messages WHERE id = ?", MAPPER, id);
        return list.stream().findFirst();
    }

    public int updateStatus(long id, String status) {
        return jdbc.update("UPDATE messages SET status = ? WHERE id = ?", status, id);
    }

    public int delete(long id) {
        return jdbc.update("DELETE FROM messages WHERE id = ?", id);
    }
}