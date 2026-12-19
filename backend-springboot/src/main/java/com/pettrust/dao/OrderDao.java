package com.pettrust.dao;

import com.pettrust.model.Order;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowCallbackHandler;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

import java.sql.Date;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

@Repository
public class OrderDao {

    public static final RowMapper<Order> MAPPER = (rs, i) -> new Order(
            rs.getString("id"),
            rs.getString("owner"),
            rs.getString("phone"),
            rs.getObject("user_id") == null ? null : rs.getLong("user_id"),
            rs.getString("service_key"),
            rs.getString("service_name"),
            rs.getString("pet_type"),
            rs.getString("breed"),
            rs.getDouble("weight"),
            rs.getString("from_city"),
            rs.getString("to_city"),
            rs.getDate("service_date").toString(),
            rs.getString("status"),
            rs.getInt("price"),
            rs.getString("vaccine"),
            rs.getString("note"),
            rs.getString("created_at"));

    private final JdbcTemplate jdbc;

    public OrderDao(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public void insert(Order o) {
        jdbc.update("INSERT INTO orders (id, owner, phone, user_id, service_key, service_name, pet_type, breed, "
                        + "weight, from_city, to_city, service_date, status, price, vaccine, note) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                o.id(), o.owner(), o.phone(), o.userId(), o.serviceKey(), o.serviceName(),
                o.petType(), o.breed(), o.weight(), o.fromCity(), o.toCity(),
                Date.valueOf(o.date()), o.status(), o.price(), o.vaccine(), o.note());
    }

    public Optional<Order> findById(String id) {
        List<Order> list = jdbc.query("SELECT * FROM orders WHERE id = ?", MAPPER, id);
        return list.stream().findFirst();
    }

    private void appendWhere(StringBuilder sql, List<Object> args,
                             String service, String keyword, String status, Long mineUserId) {
        List<String> conds = new ArrayList<>();
        if (service != null && !service.trim().isEmpty()) {
            conds.add("(service_name LIKE ? OR service_key = ?)");
            args.add(service + "%");
            args.add(service);
        }
        if (keyword != null && !keyword.trim().isEmpty()) {
            conds.add("(id LIKE ? OR breed LIKE ? OR from_city LIKE ? OR to_city LIKE ? OR owner LIKE ?)");
            String like = "%" + keyword.trim() + "%";
            for (int i = 0; i < 5; i++) {
                args.add(like);
            }
        }
        if (status != null && !status.trim().isEmpty()) {
            conds.add("status = ?");
            args.add(status);
        }
        if (mineUserId != null) {
            conds.add("user_id = ?");
            args.add(mineUserId);
        }
        if (!conds.isEmpty()) {
            sql.append(" WHERE ").append(String.join(" AND ", conds));
        }
    }

    public long countOrders(String service, String keyword, String status, Long mineUserId) {
        StringBuilder sql = new StringBuilder("SELECT COUNT(*) FROM orders");
        List<Object> args = new ArrayList<>();
        appendWhere(sql, args, service, keyword, status, mineUserId);
        Long c = jdbc.queryForObject(sql.toString(), Long.class, args.toArray());
        return c == null ? 0 : c;
    }

    public List<Order> search(String service, String keyword, String status, Long mineUserId,
                              int limit, int offset) {
        StringBuilder sql = new StringBuilder("SELECT * FROM orders");
        List<Object> args = new ArrayList<>();
        appendWhere(sql, args, service, keyword, status, mineUserId);
        sql.append(" ORDER BY service_date DESC, id DESC LIMIT ? OFFSET ?");
        args.add(limit);
        args.add(offset);
        return jdbc.query(sql.toString(), MAPPER, args.toArray());
    }

    public List<Order> listRecent(int limit) {
        return jdbc.query("SELECT * FROM orders ORDER BY service_date DESC, id DESC LIMIT ?", MAPPER, limit);
    }

    /** 带前置状态条件的乐观更新，避免两个调度同时点导致状态错乱。 */
    public int updateStatus(String id, String fromStatus, String toStatus) {
        return jdbc.update("UPDATE orders SET status = ? WHERE id = ? AND status = ?",
                toStatus, id, fromStatus);
    }

    public int delete(String id) {
        return jdbc.update("DELETE FROM orders WHERE id = ?", id);
    }

    public long countAll() {
        Long c = jdbc.queryForObject("SELECT COUNT(*) FROM orders", Long.class);
        return c == null ? 0 : c;
    }

    public Map<String, Integer> countByStatus() {
        Map<String, Integer> result = new LinkedHashMap<>();
        jdbc.query("SELECT status, COUNT(*) AS c FROM orders GROUP BY status ORDER BY c DESC",
                (RowCallbackHandler) rs -> result.put(rs.getString("status"), rs.getInt("c")));
        return result;
    }

    public Map<String, Integer> countByService() {
        Map<String, Integer> result = new LinkedHashMap<>();
        jdbc.query("SELECT service_key, COUNT(*) AS c FROM orders GROUP BY service_key ORDER BY c DESC",
                (RowCallbackHandler) rs -> result.put(rs.getString("service_key"), rs.getInt("c")));
        return result;
    }

    public int distinctToCities() {
        Integer c = jdbc.queryForObject("SELECT COUNT(DISTINCT to_city) FROM orders", Integer.class);
        return c == null ? 0 : c;
    }

    public long sumPrice() {
        Long s = jdbc.queryForObject("SELECT COALESCE(SUM(price), 0) FROM orders", Long.class);
        return s == null ? 0 : s;
    }

    /**
     * 按日取下一个流水号（PT + yyMMdd + 4 位）。先用 INSERT IGNORE 保证流水行存在，
     * 再 SELECT ... FOR UPDATE 行锁串行取号，解决旧版「查当天最大单号 +1」的并发撞号问题。
     */
    @Transactional
    public int nextSeq(String dayPrefix) {
        jdbc.update("INSERT IGNORE INTO order_seq (day_prefix, next_val) VALUES (?, 101)", dayPrefix);
        Integer current = jdbc.queryForObject(
                "SELECT next_val FROM order_seq WHERE day_prefix = ? FOR UPDATE", Integer.class, dayPrefix);
        int value = current == null ? 101 : current;
        jdbc.update("UPDATE order_seq SET next_val = ? WHERE day_prefix = ?", value + 1, dayPrefix);
        return value;
    }
}