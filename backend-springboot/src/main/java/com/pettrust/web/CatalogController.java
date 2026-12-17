package com.pettrust.web;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.pettrust.service.OrderService;
import com.pettrust.service.PricingService;
import com.pettrust.support.ApiException;
import com.pettrust.support.Data;
import com.pettrust.support.Utils;

/** 基础数据与报价：健康检查、首屏数据、服务项目、城市、参考价。 */
@RestController
@RequestMapping("/api")
public class CatalogController {

    private final OrderService orderService;
    private final PricingService pricing;

    public CatalogController(OrderService orderService, PricingService pricing) {
        this.orderService = orderService;
        this.pricing = pricing;
    }

    @GetMapping("/health")
    public Map<String, Object> health() {
        // engine 用于区分后端实现：一键启动.bat 靠它判断 8000 上跑的是不是本 SpringBoot 服务
        return Utils.map("ok", true, "service", "petturst-api", "engine", "spring-boot",
                "time", Utils.now());
    }

    /** 首屏：服务、城市、统计、最近订单 */
    @GetMapping("/bootstrap")
    public Map<String, Object> bootstrap(@RequestParam(defaultValue = "8") int limit) {
        int n = Math.max(1, Math.min(200, limit));
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("services", Data.SERVICES);
        out.put("cities", Data.CITIES);
        out.put("stats", orderService.stats());
        out.put("orders", orderService.list("", "", n));
        out.put("status_flow", Data.STATUS_FLOW);
        out.put("server_time", Utils.now());
        return out;
    }

    @GetMapping("/services")
    public Map<String, Object> services() {
        return Utils.map("items", Data.SERVICES);
    }

    @GetMapping("/cities")
    public Map<String, Object> cities() {
        return Utils.map("items", Data.CITIES);
    }

    @GetMapping("/stats")
    public Map<String, Object> stats() {
        return orderService.stats();
    }

    /** 计算参考价：服务端为准，前端只渲染明细 */
    @PostMapping("/quote")
    public Map<String, Object> quote(@RequestBody(required = false) Map<String, Object> body) {
        String service = Utils.str(body, "service", "ride");
        if (Data.serviceByKey(service) == null) {
            throw ApiException.invalid("未知的服务类型：" + service);
        }
        return pricing.quote(service,
                Utils.str(body, "from_city", "广州"),
                Utils.str(body, "to_city", "长沙"),
                Math.max(0, Math.min(3, Utils.intOf(body, "weight_index", 0))),
                Utils.boolOf(body, "urgent"),
                Utils.str(body, "tier", "108"),
                Math.max(1, Math.min(90, Utils.intOf(body, "days", 5))),
                Math.max(1, Math.min(60, Utils.intOf(body, "times", 6))),
                Utils.str(body, "pet_type", "dog"));
    }

    /** 便于前端调试：一次性拿到服务 key 列表 */
    @GetMapping("/services/keys")
    public Map<String, Object> serviceKeys() {
        List<String> keys = Data.SERVICES.stream().map(s -> String.valueOf(s.get("key"))).toList();
        return Utils.map("items", keys);
    }
}
