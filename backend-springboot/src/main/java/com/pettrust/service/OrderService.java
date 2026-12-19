package com.pettrust.service;

import com.pettrust.catalog.Catalog;
import com.pettrust.common.ApiException;
import com.pettrust.dao.MessageDao;
import com.pettrust.dao.OrderDao;
import com.pettrust.dao.OrderLogDao;
import com.pettrust.dao.UserDao;
import com.pettrust.dto.OrderCreateReq;
import com.pettrust.dto.QuoteReq;
import com.pettrust.model.Order;
import com.pettrust.model.OrderLog;
import com.pettrust.model.User;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * 订单核心业务：
 * - 报价与下单（服务端重算价格、订单归属强制取登录账号、按日流水号行锁取号）
 * - 分页/条件查询、数据脱敏（手机号仅本人与调度管理员可见完整号码）
 * - 状态机推进（仅调度管理员，乐观锁防并发重复推进）、用户取消、归属校验删除
 * - 订单流转日志（创建 / 推进 / 取消）
 */
@Service
public class OrderService {

    private static final DateTimeFormatter TIME_FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss");

    private final OrderDao orderDao;
    private final OrderLogDao logDao;
    private final MessageDao messageDao;
    private final UserDao userDao;
    private final PricingService pricing;

    public OrderService(OrderDao orderDao, OrderLogDao logDao, MessageDao messageDao,
                        UserDao userDao, PricingService pricing) {
        this.orderDao = orderDao;
        this.logDao = logDao;
        this.messageDao = messageDao;
        this.userDao = userDao;
        this.pricing = pricing;
    }

    private String now() {
        return LocalDateTime.now().format(TIME_FMT);
    }

    // ------------------------------------------------------------ 报价
    public Map<String, Object> quote(QuoteReq req) {
        String service = req.service().trim();
        Catalog.serviceByKey(service).orElseThrow(() -> new ApiException(422, "未知的服务类型：" + service));
        return pricing.quote(service, req.fromCity(), req.toCity(), req.weightIndex(),
                Boolean.TRUE.equals(req.urgent()), req.tier(), req.days(), req.times(), req.petType());
    }

    // ------------------------------------------------------------ 首屏与统计
    public Map<String, Object> bootstrap(int limit, User viewer) {
        int lim = Math.max(1, Math.min(200, limit));
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("services", Catalog.SERVICES);
        res.put("cities", Catalog.CITIES);
        res.put("stats", stats());
        List<Map<String, Object>> orders = orderDao.listRecent(lim).stream()
                .map(o -> toView(o, viewer)).collect(Collectors.toList());
        res.put("orders", orders);
        res.put("status_flow", Catalog.STATUS_FLOW);
        res.put("server_time", now());
        return res;
    }

    public Map<String, Object> stats() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("orders", orderDao.countAll());
        m.put("messages", messageDao.countAll());
        m.put("pending_messages", messageDao.countPending());
        m.put("users", userDao.count());
        m.put("by_status", orderDao.countByStatus());
        m.put("by_service", orderDao.countByService());
        m.put("cities_touched", orderDao.distinctToCities());
        m.put("total_amount", orderDao.sumPrice());
        return m;
    }

    // ------------------------------------------------------------ 查询
    public Map<String, Object> listOrders(String service, String keyword, String status,
                                          boolean mine, int page, int pageSize, User viewer) {
        if (mine && viewer == null) {
            throw new ApiException(401, "请先登录后再查看我的订单");
        }
        int p = Math.max(1, page);
        int size = Math.max(1, Math.min(100, pageSize));
        Long mineUserId = mine ? viewer.id() : null;
        long total = orderDao.countOrders(service, keyword, status, mineUserId);
        List<Order> rows = orderDao.search(service, keyword, status, mineUserId, size, (p - 1) * size);
        List<Map<String, Object>> items = new ArrayList<>();
        for (Order o : rows) {
            items.add(toView(o, viewer));
        }
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("total", total);
        res.put("page", p);
        res.put("page_size", size);
        res.put("pages", (total + size - 1) / size);
        res.put("items", items);
        return res;
    }

    public Map<String, Object> detail(String id, User viewer) {
        Order o = findOrder(id);
        Map<String, Object> m = toView(o, viewer);
        List<Map<String, Object>> logs = new ArrayList<>();
        for (OrderLog l : logDao.listByOrder(id)) {
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("id", l.id());
            row.put("action", l.action());
            row.put("from_status", l.fromStatus());
            row.put("to_status", l.toStatus());
            row.put("operator", l.operator());
            row.put("note", l.note());
            row.put("created_at", l.createdAt());
            logs.add(row);
        }
        m.put("logs", logs);
        return m;
    }

    private Order findOrder(String id) {
        return orderDao.findById(id).orElseThrow(() -> new ApiException(404, "订单不存在"));
    }

    // ------------------------------------------------------------ 下单
    @Transactional
    public Map<String, Object> createOrder(User user, OrderCreateReq req) {
        String serviceKey = req.service().trim();
        Map<String, Object> svc = Catalog.serviceByKey(serviceKey)
                .orElseThrow(() -> new ApiException(422, "未知的服务类型：" + serviceKey));
        LocalDate d;
        try {
            d = LocalDate.parse(req.date().trim());
        } catch (Exception e) {
            throw new ApiException(422, "接宠日期格式应为 YYYY-MM-DD");
        }
        if (d.isBefore(LocalDate.now())) {
            throw new ApiException(422, "接宠日期不能早于今天");
        }
        double weight = req.weight();
        int price = 0;
        if ("ride".equals(serviceKey) || "escort".equals(serviceKey)) {
            Map<String, Object> quote = pricing.quote(serviceKey, req.fromCity().trim(), req.toCity().trim(),
                    pricing.weightIndexOf(weight), false, "108", 5, 6, "dog");
            price = (int) quote.get("total");
        }
        String dateStr = d.toString();
        String id = nextOrderId(dateStr);
        // 订单归属固定取当前登录账号，忽略前端传的 owner / phone，避免冒名下单
        String owner = (user.nickname() != null && !user.nickname().trim().isEmpty()) ? user.nickname() : user.username();
        String phone = (user.phone() != null && !user.phone().trim().isEmpty()) ? user.phone() : req.phone().trim();
        Order order = new Order(id, owner, phone, user.id(), serviceKey,
                (String) svc.get("name"), req.petType().trim(), req.breed().trim(), weight,
                req.fromCity().trim(), req.toCity().trim(), dateStr, "已预约", price,
                req.vaccine().trim(), req.note().trim(), "");
        orderDao.insert(order);
        logDao.insert(id, "创建订单", "", "已预约", owner, "在线预约提交");
        return detail(id, user);
    }

    private String nextOrderId(String dateStr) {
        String prefix = "PT" + dateStr.replace("-", "").substring(2);
        int seq = orderDao.nextSeq(prefix);
        return prefix + String.format("%04d", seq);
    }

    // ------------------------------------------------------------ 状态推进（调度管理员）
    @Transactional
    public Map<String, Object> advanceStatus(String id, String target, User admin) {
        Order o = findOrder(id);
        List<String> allowed = Catalog.nextForward(o.status());
        if (target == null || !allowed.contains(target)) {
            throw new ApiException(409, "状态不能从「" + o.status() + "」直接变成「" + target
                    + "」，可选：" + (allowed.isEmpty() ? "无" : allowed));
        }
        int rows = orderDao.updateStatus(id, o.status(), target);
        if (rows == 0) {
            throw new ApiException(409, "订单状态刚刚发生了变化，请刷新后重试");
        }
        String operator = admin.nickname() != null && !admin.nickname().trim().isEmpty() ? admin.nickname() : admin.username();
        logDao.insert(id, "状态推进", o.status(), target, operator, "调度后台操作");
        return detail(id, admin);
    }

    // ------------------------------------------------------------ 取消（用户 / 管理员）
    @Transactional
    public Map<String, Object> cancelOrder(String id, User user) {
        Order o = findOrder(id);
        boolean mine = isMine(o, user);
        boolean admin = "ADMIN".equals(user.role());
        if (!mine && !admin) {
            throw new ApiException(403, "只能取消自己名下的订单");
        }
        if (!"已预约".equals(o.status())) {
            throw new ApiException(409, "当前状态为「" + o.status() + "」，只有「已预约」的订单可以取消");
        }
        int rows = orderDao.updateStatus(id, "已预约", Catalog.STATUS_CANCELLED);
        if (rows == 0) {
            throw new ApiException(409, "订单状态刚刚发生了变化，请刷新后重试");
        }
        String operator = (user.nickname() != null && !user.nickname().trim().isEmpty()) ? user.nickname() : user.username();
        logDao.insert(id, "取消订单", "已预约", Catalog.STATUS_CANCELLED, operator, "用户主动取消");
        return detail(id, user);
    }

    // ------------------------------------------------------------ 删除
    @Transactional
    public Map<String, Object> deleteOrder(String id, User user) {
        Order o = findOrder(id);
        boolean admin = "ADMIN".equals(user.role());
        if (!admin && !isMine(o, user)) {
            throw new ApiException(403, "只能删除自己名下（手机号一致）的订单");
        }
        if (Catalog.ACTIVE_STATUSES.contains(o.status())) {
            throw new ApiException(409, "订单正在服务中，不能删除，请先完成订单");
        }
        orderDao.delete(id);
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("ok", true);
        res.put("id", id);
        res.put("message", "订单 " + id + " 已删除");
        return res;
    }

    // ------------------------------------------------------------ 辅助
    private boolean isMine(Order o, User user) {
        if (user == null) {
            return false;
        }
        if (o.userId() != null && o.userId() == user.id()) {
            return true;
        }
        return o.phone() != null && o.phone().equals(user.phone());
    }

    private String maskPhone(String phone) {
        if (phone == null) {
            return "";
        }
        return phone.replaceAll("^(\\d{3})\\d{4}(\\d{4})$", "$1****$2");
    }

    private List<Map<String, Object>> timeline(String status) {
        int current;
        if ("运输中".equals(status) || "寄养中".equals(status)) {
            current = 2;
        } else if ("已送达".equals(status)) {
            current = 3;
        } else if ("已完成".equals(status)) {
            current = 4;
        } else if ("已接宠".equals(status)) {
            current = 1;
        } else if (Catalog.STATUS_CANCELLED.equals(status)) {
            current = -1;
        } else {
            current = 0;
        }
        List<Map<String, Object>> list = new ArrayList<>();
        for (int i = 0; i < Catalog.TIMELINE_STEPS.size(); i++) {
            Map<String, String> step = Catalog.TIMELINE_STEPS.get(i);
            String state;
            if (current < 0) {
                state = "cancel";
            } else if (i < current) {
                state = "done";
            } else if (i == current) {
                state = "now";
            } else {
                state = "todo";
            }
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("title", step.get("title"));
            row.put("note", step.get("note"));
            row.put("state", state);
            list.add(row);
        }
        return list;
    }

    /** 统一的订单出参：手机号脱敏 + 时间线 + 下一步状态 + 当前用户可操作性标记。 */
    public Map<String, Object> toView(Order o, User viewer) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", o.id());
        m.put("owner", o.owner());
        boolean admin = viewer != null && "ADMIN".equals(viewer.role());
        boolean mine = isMine(o, viewer);
        boolean canSeePhone = admin || mine;
        m.put("phone", canSeePhone ? o.phone() : maskPhone(o.phone()));
        m.put("service_key", o.serviceKey());
        m.put("service_name", o.serviceName());
        m.put("pet_type", o.petType());
        m.put("breed", o.breed());
        m.put("weight", o.weight());
        m.put("from_city", o.fromCity());
        m.put("to_city", o.toCity());
        m.put("date", o.date());
        m.put("status", o.status());
        m.put("price", o.price());
        m.put("vaccine", o.vaccine());
        m.put("note", o.note());
        m.put("created_at", o.createdAt());
        m.put("timeline", timeline(o.status()));
        m.put("price_text", o.price() > 0 ? pricing.money(o.price()) : "免费 / 面议");
        m.put("next_status", Catalog.nextForward(o.status()));
        m.put("mine", mine);
        m.put("can_cancel", "已预约".equals(o.status()) && (mine || admin));
        m.put("can_delete", (mine || admin) && !Catalog.ACTIVE_STATUSES.contains(o.status()));
        return m;
    }
}