package com.pettrust.controller;

import com.pettrust.config.LoginUser;
import com.pettrust.config.RequireAdmin;
import com.pettrust.config.RequireLogin;
import com.pettrust.dto.OrderCreateReq;
import com.pettrust.dto.StatusReq;
import com.pettrust.model.User;
import com.pettrust.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/orders")
public class OrderController {

    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @GetMapping
    public Map<String, Object> list(@RequestParam(defaultValue = "") String service,
                                    @RequestParam(defaultValue = "") String keyword,
                                    @RequestParam(defaultValue = "") String status,
                                    @RequestParam(defaultValue = "false") boolean mine,
                                    @RequestParam(defaultValue = "1") int page,
                                    @RequestParam(defaultValue = "12") int pageSize,
                                    @LoginUser User viewer) {
        return orderService.listOrders(service, keyword, status, mine, page, pageSize, viewer);
    }

    @GetMapping("/{id}")
    public Map<String, Object> detail(@PathVariable String id, @LoginUser User viewer) {
        return orderService.detail(id, viewer);
    }

    @RequireLogin
    @PostMapping
    public ResponseEntity<Map<String, Object>> create(@Valid @RequestBody OrderCreateReq req,
                                                      @LoginUser User user) {
        return ResponseEntity.status(HttpStatus.CREATED).body(orderService.createOrder(user, req));
    }

    @RequireLogin
    @DeleteMapping("/{id}")
    public Map<String, Object> delete(@PathVariable String id, @LoginUser User user) {
        return orderService.deleteOrder(id, user);
    }

    @RequireAdmin
    @PatchMapping("/{id}/status")
    public Map<String, Object> advanceStatus(@PathVariable String id, @Valid @RequestBody StatusReq req,
                                             @LoginUser User admin) {
        return orderService.advanceStatus(id, req.status(), admin);
    }

    @RequireLogin
    @PostMapping("/{id}/cancel")
    public Map<String, Object> cancel(@PathVariable String id, @LoginUser User user) {
        return orderService.cancelOrder(id, user);
    }
}