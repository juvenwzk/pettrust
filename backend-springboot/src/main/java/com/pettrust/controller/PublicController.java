package com.pettrust.controller;

import com.pettrust.catalog.Catalog;
import com.pettrust.config.LoginUser;
import com.pettrust.dto.MessageReq;
import com.pettrust.dto.QuoteReq;
import com.pettrust.model.User;
import com.pettrust.service.MessageService;
import com.pettrust.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.LinkedHashMap;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class PublicController {

    private static final DateTimeFormatter TIME_FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss");

    private final JdbcTemplate jdbc;
    private final OrderService orderService;
    private final MessageService messageService;

    public PublicController(JdbcTemplate jdbc, OrderService orderService, MessageService messageService) {
        this.jdbc = jdbc;
        this.orderService = orderService;
        this.messageService = messageService;
    }

    @GetMapping("/health")
    public Map<String, Object> health() {
        Integer one = jdbc.queryForObject("SELECT 1", Integer.class);
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("ok", one != null && one == 1);
        m.put("service", "pettrust-api");
        m.put("time", LocalDateTime.now().format(TIME_FMT));
        m.put("engine", "Spring Boot 3.3.5");
        m.put("database", "MySQL");
        return m;
    }

    @GetMapping("/services")
    public Map<String, Object> services() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("items", Catalog.SERVICES);
        return m;
    }

    @GetMapping("/cities")
    public Map<String, Object> cities() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("items", Catalog.CITIES);
        return m;
    }

    @GetMapping("/bootstrap")
    public Map<String, Object> bootstrap(@RequestParam(defaultValue = "8") int limit,
                                         @LoginUser User viewer) {
        return orderService.bootstrap(limit, viewer);
    }

    @GetMapping("/stats")
    public Map<String, Object> stats() {
        return orderService.stats();
    }

    @PostMapping("/quote")
    public Map<String, Object> quote(@Valid @RequestBody QuoteReq req) {
        return orderService.quote(req);
    }

    @PostMapping("/messages")
    public ResponseEntity<Map<String, Object>> createMessage(@Valid @RequestBody MessageReq req) {
        return ResponseEntity.status(HttpStatus.CREATED).body(messageService.create(req));
    }
}