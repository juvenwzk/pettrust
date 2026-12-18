package com.pettrust.controller;

import com.pettrust.config.RequireAdmin;
import com.pettrust.dto.MessageStatusReq;
import com.pettrust.service.MessageService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.Map;

/** 调度后台：客户留言管理（查看、标记处理状态、删除）。 */
@RequireAdmin
@RestController
@RequestMapping("/api/admin")
public class AdminController {

    private final MessageService messageService;

    public AdminController(MessageService messageService) {
        this.messageService = messageService;
    }

    @GetMapping("/messages")
    public Map<String, Object> messages(@RequestParam(defaultValue = "1") int page,
                                        @RequestParam(defaultValue = "10") int pageSize,
                                        @RequestParam(defaultValue = "") String keyword) {
        return messageService.adminList(keyword, page, pageSize);
    }

    @PatchMapping("/messages/{id}")
    public Map<String, Object> updateMessage(@PathVariable long id,
                                             @Valid @RequestBody MessageStatusReq req) {
        return messageService.updateStatus(id, req.status());
    }

    @DeleteMapping("/messages/{id}")
    public Map<String, Object> deleteMessage(@PathVariable long id) {
        messageService.delete(id);
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("ok", true);
        m.put("id", id);
        return m;
    }
}