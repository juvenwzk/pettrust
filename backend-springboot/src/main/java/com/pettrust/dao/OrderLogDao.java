package com.pettrust.dao;

import com.pettrust.model.OrderLog;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public class OrderLogDao {

    private static final RowMapper<OrderLog> MAPPER = (rs, i) -> new OrderLog(
            rs.getLong("id"),
            rs.getString("order_id"),
            rs.getString("action"),
            rs.getString("from_status"),
            rs.getString("to_status"),
            rs.getString("operator"),
            rs.getString("note"),
            rs.getString("created_at"));

    private final JdbcTemplate jdbc;

    public OrderLogDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void insert(String orderId, String action, String fromStatus, String toStatus,
                       String operator, String note) {
        jdbc.update("INSERT INTO order_logs (order_id, action, from_status, to_status, operator, note) "
                        + "VALUES (?, ?, ?, ?, ?, ?)",
                orderId, action, fromStatus == null ? "" : fromStatus,
                toStatus == null ? "" : toStatus, operator, note == null ? "" : note);
    }

    public List<OrderLog> listByOrder(String orderId) {
        return jdbc.query("SELECT * FROM order_logs WHERE order_id = ? ORDER BY id ASC", MAPPER, orderId);
    }
}