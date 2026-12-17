package com.pettrust.web;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import jakarta.servlet.http.HttpServletRequest;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.pettrust.service.AuthService;
import com.pettrust.service.OrderService;
import com.pettrust.support.Utils;

/** 订单：列表、详情、提交预约（需登录）、推进状态、删除（需登录）。 */
@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private final OrderService orderService;
    private final AuthService auth;

    public OrderController(OrderService orderService, AuthService auth) {
        this.orderService = orderService;
        this.auth = auth;
    }

    @GetMapping
    public Map<String, Object> list(@RequestParam(defaultValue = "") String service,
                                    @RequestParam(defaultValue = "") String keyword,
                                    @RequestParam(defaultValue = "50") int limit) {
        List<Map<String, Object>> items = orderService.list(service, keyword, Math.max(1, Math.min(200, limit)));
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("total", items.size());
        out.put("items", items);
        return out;
    }

    @GetMapping("/{id}")
    public Map<String, Object> detail(@PathVariable String id) {
        return orderService.get(id);
    }

    @PostMapping
    public ResponseEntity<Map<String, Object>> create(@RequestBody(required = false) Map<String, Object> body,
                                                     @org.springframework.web.bind.annotation.RequestHeader(
                                                             value = "Authorization", required = false) String authorization) {
        Map<String, Object> user = auth.requireUser(authorization);
        return ResponseEntity.status(HttpStatus.CREATED).body(orderService.create(body, user));
    }

    @PatchMapping("/{id}/status")
    public Map<String, Object> changeStatus(@PathVariable String id,
                                            @RequestBody(required = false) Map<String, Object> body) {
        return orderService.changeStatus(id, Utils.str(body, "status", ""));
    }

    @RequestMapping(value = "/{id}", method = RequestMethod.DELETE)
    public Map<String, Object> delete(@PathVariable String id,
                                      @org.springframework.web.bind.annotation.RequestHeader(
                                              value = "Authorization", required = false) String authorization) {
        Map<String, Object> user = auth.requireUser(authorization);
        orderService.delete(id, user);
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("ok", true);
        out.put("id", id);
        out.put("message", "订单 " + id + " 已删除");
        return out;
    }
}
