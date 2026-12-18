package com.pettrust.service;

import org.springframework.stereotype.Component;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** 简单的登录失败限速：同一用户名 10 分钟内连续失败 5 次，暂时锁定 10 分钟（内存实现）。 */
@Component
public class LoginAttemptService {

    private static final int MAX_FAILS = 5;
    private static final Duration WINDOW = Duration.ofMinutes(10);

    private final Map<String, Deque<Instant>> failures = new ConcurrentHashMap<>();

    private void prune(String key, Instant now) {
        Deque<Instant> deque = failures.get(key);
        if (deque == null) {
            return;
        }
        synchronized (deque) {
            while (!deque.isEmpty() && Duration.between(deque.peekFirst(), now).compareTo(WINDOW) > 0) {
                deque.pollFirst();
            }
        }
    }

    public boolean isBlocked(String key) {
        Instant now = Instant.now();
        prune(key, now);
        Deque<Instant> deque = failures.get(key);
        if (deque == null) {
            return false;
        }
        synchronized (deque) {
            return deque.size() >= MAX_FAILS;
        }
    }

    public void recordFailure(String key) {
        Instant now = Instant.now();
        Deque<Instant> deque = failures.computeIfAbsent(key, k -> new ArrayDeque<>());
        synchronized (deque) {
            deque.addLast(now);
            while (!deque.isEmpty() && Duration.between(deque.peekFirst(), now).compareTo(WINDOW) > 0) {
                deque.pollFirst();
            }
        }
    }

    public void clear(String key) {
        failures.remove(key);
    }
}