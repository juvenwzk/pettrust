package com.pettrust.service;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.stereotype.Service;

import com.pettrust.repo.OrderRepository;
import com.pettrust.support.ApiException;
import com.pettrust.support.Data;
import com.pettrust.support.Utils;

/** 订单业务：价格估算、状态机、时间线拼装。 */
@Service
public class OrderService {

    private final OrderRepository orders;
    private final PricingService pricing;

    public OrderService(OrderRepository orders, PricingService pricing) {
        this.orders = orders;
        this.pricing = pricing;
    }

    public List<Map<String, Object>> list(String service, String keyword, int limit) {
        List<Map<String, Object>> rows = orders.list(service, keyword, limit);
        List<Map<String, Object>> out = new ArrayList<>(rows.size());
        for (Map<String, Object> r : rows) {
            out.add(withTimeline(r));
        }
        return out;
    }

    public Map<String, Object> get(String id) {
        Map<String, Object> row = orders.get(id);
        if (row == null) {
            throw ApiException.notFound("订单不存在");
        }
        return withTimeline(row);
    }

    /** 按服务类型估算下单金额，无法估算的返回 0（前端显示面议） */
    public int estimate(String serviceKey, Map<String, Object> data) {
        if (!"ride".equals(serviceKey) && !"escort".equals(serviceKey)) {
            return 0;
        }
        Map<String, Object> q = pricing.quote(serviceKey,
                String.valueOf(data.get("from_city")), String.valueOf(data.get("to_city")),
                pricing.weightIndexOf(((Number) data.get("weight")).doubleValue()),
                false, "108", 5, 6, "dog");
        return ((Number) q.get("total")).intValue();
    }

    /** 把状态翻译成 5 个节点，便于前端画进度条 */
    public Map<String, Object> withTimeline(Map<String, Object> order) {
        String status = String.valueOf(order.get("status"));
        int current;
        if ("运输中".equals(status) || "寄养中".equals(status)) {
            current = 2;
        } else if ("已送达".equals(status)) {
            current = 3;
        } else if ("已完成".equals(status)) {
            current = 4;
        } else if ("已接宠".equals(status)) {
            current = 1;
        } else {
            current = 0;
        }

        List<Map<String, String>> timeline = new ArrayList<>();
        for (int i = 0; i < Data.TIMELINE_STEPS.size(); i++) {
            Map<String, String> step = Data.TIMELINE_STEPS.get(i);
            Map<String, String> item = new LinkedHashMap<>();
            item.put("title", step.get("title"));
            item.put("note", step.get("note"));
            item.put("state", i < current ? "done" : (i == current ? "now" : "todo"));
            timeline.add(item);
        }

        Map<String, Object> out = new LinkedHashMap<>(order);
        out.put("timeline", timeline);
        int price = ((Number) order.get("price")).intValue();
        out.put("price_text", price > 0 ? PricingService.money(price) : "免费 / 面议");
        out.put("next_status", Data.STATUS_NEXT.getOrDefault(status, List.of()));
        return out;
    }

    /** 提交预约：归属强制取当前登录账号，避免前端改联系人/手机号冒名下单 */
    public Map<String, Object> create(Map<String, Object> body, Map<String, Object> user) {
        String service = Utils.str(body, "service", "");
        Map<String, Object> svc = Data.serviceByKey(service);
        if (svc == null) {
            throw ApiException.invalid("未知的服务类型：" + service);
        }

        String breed = Utils.requireLen(Utils.str(body, "breed", ""), 1, 30, "宠物品种");
        double weight = Utils.doubleOf(body, "weight", -1);
        if (weight <= 0 || weight > 90) {
            throw ApiException.invalid("体重需要在 0 - 90 公斤之间");
        }
        String fromCity = Utils.requireLen(Utils.str(body, "from_city", ""), 1, 20, "出发城市");
        String toCity = Utils.requireLen(Utils.str(body, "to_city", ""), 1, 20, "目的城市");
        String date = Utils.str(body, "date", "");
        if (!date.matches("\\d{4}-\\d{2}-\\d{2}")) {
            throw ApiException.invalid("接宠日期格式应为 YYYY-MM-DD");
        }
        if (date.compareTo(Utils.today()) < 0) {
            throw ApiException.invalid("接宠日期不能早于今天");
        }
        String petType = Utils.str(body, "pet_type", "犬");
        String vaccine = Utils.str(body, "vaccine", "");
        String note = Utils.str(body, "note", "");
        if (vaccine.length() > 100) {
            throw ApiException.invalid("疫苗情况最多 100 字");
        }
        if (note.length() > 500) {
            throw ApiException.invalid("备注最多 500 字");
        }
        String payloadPhone = Utils.str(body, "phone", "");
        if (!payloadPhone.isEmpty() && !payloadPhone.matches("^1[3-9]\\d{9}$")) {
            throw ApiException.invalid("手机号格式不正确");
        }

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("owner", Utils.str(user, "nickname", Utils.str(user, "username", "用户")));
        data.put("phone", Utils.str(user, "phone", payloadPhone));
        data.put("user_id", user.get("id"));
        data.put("service_key", service);
        data.put("service_name", svc.get("name"));
        data.put("pet_type", petType);
        data.put("breed", breed);
        data.put("weight", weight);
        data.put("from_city", fromCity);
        data.put("to_city", toCity);
        data.put("date", date);
        data.put("vaccine", vaccine);
        data.put("note", note);
        data.put("price", estimate(service, data));

        return withTimeline(orders.insert(data));
    }

    /** 推进一步订单状态（调度后台用），非法流转返回 409 */
    public Map<String, Object> changeStatus(String id, String next) {
        Map<String, Object> order = orders.get(id);
        if (order == null) {
            throw ApiException.notFound("订单不存在");
        }
        String current = String.valueOf(order.get("status"));
        List<String> allowed = Data.STATUS_NEXT.getOrDefault(current, List.of());
        if (!allowed.contains(next)) {
            throw ApiException.conflict("状态不能从「" + current + "」直接变成「" + next + "」，可选："
                    + (allowed.isEmpty() ? "无" : String.join(" / ", allowed)));
        }
        return withTimeline(orders.updateStatus(id, next));
    }

    public void delete(String id, Map<String, Object> user) {
        Map<String, Object> order = orders.get(id);
        if (order == null) {
            throw ApiException.notFound("订单不存在");
        }
        Object uid = order.get("user_id");
        boolean mine = uid != null && String.valueOf(uid).equals(String.valueOf(user.get("id")));
        boolean samePhone = !String.valueOf(order.get("phone")).isEmpty()
                && String.valueOf(order.get("phone")).equals(String.valueOf(user.get("phone")));
        if (!mine && !samePhone) {
            throw ApiException.forbidden("只能删除自己名下（手机号一致）的订单");
        }
        orders.delete(id);
    }

    public Map<String, Object> stats() {
        return orders.stats();
    }

    public int count() {
        return orders.count();
    }
}
