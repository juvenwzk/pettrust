package com.pettrust.repo;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import com.pettrust.support.Utils;

/** 订单表读写（JdbcTemplate + MySQL，SQL 与原 SQLite 版一一对应）。 */
@Repository
public class OrderRepository {

    private final JdbcTemplate jdbc;

    public OrderRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** 行 -> 前端字段名（与 FastAPI 返回的 dict 键名完全一致） */
    private Map<String, Object> toMap(Map<String, Object> row) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", row.get("id"));
        m.put("owner", row.get("owner"));
        m.put("phone", row.get("phone"));
        Object uid = row.get("user_id");
        m.put("user_id", uid == null ? null : ((Number) uid).longValue());
        m.put("service_key", row.get("service_key"));
        m.put("service_name", row.get("service_name"));
        m.put("pet_type", row.get("pet_type"));
        m.put("breed", row.get("breed"));
        m.put("weight", Utils.tidy((Number) row.get("weight")));
        m.put("from_city", row.get("from_city"));
        m.put("to_city", row.get("to_city"));
        m.put("date", row.get("date"));
        m.put("status", row.get("status"));
        Object price = row.get("price");
        m.put("price", price == null ? 0 : ((Number) price).intValue());
        m.put("vaccine", row.get("vaccine") == null ? "" : row.get("vaccine"));
        m.put("note", row.get("note") == null ? "" : row.get("note"));
        m.put("created_at", row.get("created_at"));
        return m;
    }

    public List<Map<String, Object>> list(String service, String keyword, int limit) {
        StringBuilder sql = new StringBuilder("SELECT * FROM orders");
        List<Object> args = new ArrayList<>();
        List<String> where = new ArrayList<>();
        if (service != null && !service.isBlank()) {
            where.add("(service_name LIKE ? OR service_key = ?)");
            args.add(service + "%");
            args.add(service);
        }
        if (keyword != null && !keyword.isBlank()) {
            where.add("(id LIKE ? OR breed LIKE ? OR from_city LIKE ? OR to_city LIKE ? OR owner LIKE ?)");
            String like = "%" + keyword + "%";
            for (int i = 0; i < 5; i++) {
                args.add(like);
            }
        }
        if (!where.isEmpty()) {
            sql.append(" WHERE ").append(String.join(" AND ", where));
        }
        sql.append(" ORDER BY `date` DESC, id DESC LIMIT ?");
        args.add(Math.max(1, Math.min(200, limit)));

        List<Map<String, Object>> rows = jdbc.queryForList(sql.toString(), args.toArray());
        List<Map<String, Object>> out = new ArrayList<>(rows.size());
        for (Map<String, Object> r : rows) {
            out.add(toMap(r));
        }
        return out;
    }

    public Map<String, Object> get(String id) {
        List<Map<String, Object>> rows = jdbc.queryForList("SELECT * FROM orders WHERE id = ?", id);
        return rows.isEmpty() ? null : toMap(rows.get(0));
    }

    /** 订单号：PT + yymmdd + 4 位流水，例如 PT2612170125 */
    public String nextOrderId(String dateStr) {
        String compact = dateStr.replace("-", "");
        String prefix = "PT" + compact.substring(2);
        List<String> ids = jdbc.queryForList(
                "SELECT id FROM orders WHERE id LIKE ? ORDER BY id DESC LIMIT 1", String.class, prefix + "%");
        int seq = 101;
        if (!ids.isEmpty()) {
            String last = ids.get(0);
            try {
                seq = Integer.parseInt(last.substring(last.length() - 4)) + 1;
            } catch (NumberFormatException e) {
                seq = 101;
            }
        }
        return prefix + String.format("%04d", seq);
    }

    public Map<String, Object> insert(Map<String, Object> data) {
        String id = nextOrderId(String.valueOf(data.get("date")));
        jdbc.update("""
                        INSERT INTO orders
                            (id, owner, phone, user_id, service_key, service_name, pet_type, breed, weight,
                             from_city, to_city, `date`, status, price, vaccine, note, created_at)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,'已预约',?,?,?,?)
                        """,
                id, data.get("owner"), data.get("phone"), data.get("user_id"),
                data.get("service_key"), data.get("service_name"), data.get("pet_type"), data.get("breed"),
                data.get("weight"), data.get("from_city"), data.get("to_city"), data.get("date"),
                data.get("price"), data.getOrDefault("vaccine", ""), data.getOrDefault("note", ""),
                Utils.now());
        return get(id);
    }

    public Map<String, Object> updateStatus(String id, String status) {
        jdbc.update("UPDATE orders SET status = ? WHERE id = ?", status, id);
        return get(id);
    }

    public boolean delete(String id) {
        return jdbc.update("DELETE FROM orders WHERE id = ?", id) > 0;
    }

    public Map<String, Object> stats() {
        Map<String, Object> out = new LinkedHashMap<>();
        Integer total = jdbc.queryForObject("SELECT COUNT(*) FROM orders", Integer.class);
        out.put("orders", total == null ? 0 : total);

        Map<String, Object> byStatus = new LinkedHashMap<>();
        for (Map<String, Object> r : jdbc.queryForList(
                "SELECT status, COUNT(*) AS c FROM orders GROUP BY status")) {
            byStatus.put(String.valueOf(r.get("status")), ((Number) r.get("c")).intValue());
        }
        out.put("by_status", byStatus);

        Integer cities = jdbc.queryForObject("SELECT COUNT(DISTINCT to_city) FROM orders", Integer.class);
        out.put("cities_touched", cities == null ? 0 : cities);

        Integer messages = jdbc.queryForObject("SELECT COUNT(*) FROM messages", Integer.class);
        out.put("messages", messages == null ? 0 : messages);
        return out;
    }

    public int count() {
        Integer c = jdbc.queryForObject("SELECT COUNT(*) FROM orders", Integer.class);
        return c == null ? 0 : c;
    }
}
