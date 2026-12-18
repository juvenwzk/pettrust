package com.pettrust.service;

import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** 报价规则单元测试：验证与旧版 Python 规则保持一致的关键算例。 */
class PricingServiceTest {

    private final PricingService pricing = new PricingService();

    @Test
    void rideGuangzhouToChangsha() {
        // 广州 0 km → 长沙 690 km，5-15 公斤档（weightIndex = 1）：
        // 168 + 690×1.15 + (168+793.5)×0.15 + 20 = 1125.725 → 1126
        Map<String, Object> q = pricing.quote("ride", "广州", "长沙", 1, false, "108", 5, 6, "dog");
        assertEquals(690, q.get("distance_km"));
        assertEquals(1126, q.get("total"));
        assertEquals("¥1,126", q.get("total_text"));
    }

    @Test
    void rideUrgentAddsQuarter() {
        Map<String, Object> q = pricing.quote("ride", "广州", "长沙", 1, true, "108", 5, 6, "dog");
        assertEquals(1407, q.get("total")); // 1125.725 × 1.25 = 1407.15
    }

    @Test
    void fosterCatDiscountAndPickup() {
        // 108 元/天 × 0.85 × 5 天 + 60 = 519
        Map<String, Object> q = pricing.quote("foster", "广州", "广州", 0, false, "108", 5, 6, "cat");
        assertEquals(519, q.get("total"));
    }

    @Test
    void feedSixTimesDiscount() {
        // (58×6 + 20) × 0.9 = 331.2 → 331
        Map<String, Object> q = pricing.quote("feed", "广州", "广州", 0, false, "108", 5, 6, "dog");
        assertEquals(331, q.get("total"));
    }

    @Test
    void escortSameCity() {
        // 同城 24 km：168 + 24×1.6 = 206.4 → 206
        Map<String, Object> q = pricing.quote("escort", "广州", "广州", 0, false, "108", 5, 6, "dog");
        assertEquals(24, q.get("distance_km"));
        assertEquals(206, q.get("total"));
    }

    @Test
    void healthAndTrustAreFreeOrNegotiable() {
        Map<String, Object> health = pricing.quote("health", "广州", "广州", 0, false, "108", 5, 6, "dog");
        assertEquals(0, health.get("total"));
        assertEquals("面议 / 免费", health.get("total_text"));
        assertTrue(health.get("rows").toString().contains("健康档案建档"));
    }
}