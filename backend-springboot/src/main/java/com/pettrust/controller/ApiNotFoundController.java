package com.pettrust.controller;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.Map;

/** 未匹配到任何 /api 接口时的统一 404 JSON（Spring Boot 2.7 / Spring 5 没有 NoResourceFoundException）。 */
@RestController
public class ApiNotFoundController {

    @RequestMapping({"/api", "/api/**"})
    public ResponseEntity<Map<String, Object>> notFound() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("detail", "接口不存在");
        m.put("status", 404);
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(m);
    }
}