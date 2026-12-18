package com.pettrust.service;

import com.pettrust.common.ApiException;
import com.pettrust.dao.MessageDao;
import com.pettrust.dto.MessageReq;
import com.pettrust.model.Message;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
public class MessageService {

    private final MessageDao messageDao;

    public MessageService(MessageDao messageDao) {
        this.messageDao = messageDao;
    }

    public Map<String, Object> create(MessageReq req) {
        long id = messageDao.insert(req.name().trim(), req.phone().trim(), req.content().trim());
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("ok", true);
        res.put("id", id);
        res.put("message", "留言已收到，客服会在 2 小时内联系您");
        return res;
    }

    private Map<String, Object> toView(Message m) {
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("id", m.id());
        row.put("name", m.name());
        row.put("phone", m.phone());
        row.put("content", m.content());
        row.put("status", m.status());
        row.put("created_at", m.createdAt());
        return row;
    }

    public Map<String, Object> adminList(String keyword, int page, int pageSize) {
        int p = Math.max(1, page);
        int size = Math.max(1, Math.min(100, pageSize));
        long total = messageDao.count(keyword);
        List<Map<String, Object>> items = new ArrayList<>();
        for (Message m : messageDao.search(keyword, size, (p - 1) * size)) {
            items.add(toView(m));
        }
        Map<String, Object> res = new LinkedHashMap<>();
        res.put("total", total);
        res.put("page", p);
        res.put("page_size", size);
        res.put("pages", (total + size - 1) / size);
        res.put("items", items);
        return res;
    }

    public Map<String, Object> updateStatus(long id, String status) {
        int rows = messageDao.updateStatus(id, status);
        if (rows == 0) {
            throw new ApiException(404, "留言不存在");
        }
        Message m = messageDao.findById(id).orElseThrow(() -> new ApiException(404, "留言不存在"));
        return toView(m);
    }

    public void delete(long id) {
        int rows = messageDao.delete(id);
        if (rows == 0) {
            throw new ApiException(404, "留言不存在");
        }
    }
}