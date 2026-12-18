package com.pettrust.service;

import com.pettrust.catalog.Catalog;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * 报价规则（与旧版 pricing.py 完全一致，服务端为唯一权威计算方）：
 * - 专车托运 ride：168 + 里程×1.15 + 体重系数附加 + 20 保险，加急 ×1.25
 * - 家庭寄养 foster：日价（78/108/158，猫 85 折）× 天数 + 60 接送
 * - 上门喂养 feed：58 × 次数 + 20 交通，满 6 次 9 折
 * - 门到门接送 escort：168 + 里程×1.6，加急 +30%
 * - 健康档案 / 托付保障：免费或面议
 */
@Service
public class PricingService {

    public String money(double value) {
        return "¥" + String.format(Locale.CHINA, "%,d", Math.round(value));
    }

    public int distance(String fromCity, String toCity) {
        if (fromCity == null || toCity == null || fromCity.isBlank() || toCity.isBlank()) {
            return 0;
        }
        if (fromCity.equals(toCity)) {
            return 24;
        }
        int a = Catalog.CITY_KM.getOrDefault(fromCity, 0);
        int b = Catalog.CITY_KM.getOrDefault(toCity, 0);
        return Math.abs(a - b);
    }

    public int weightIndexOf(double weightKg) {
        if (weightKg <= 5) {
            return 0;
        }
        if (weightKg <= 15) {
            return 1;
        }
        if (weightKg <= 30) {
            return 2;
        }
        return 3;
    }

    private Map<String, Object> row(String label, String value) {
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("label", label);
        row.put("value", value);
        return row;
    }

    public Map<String, Object> quote(String service, String fromCity, String toCity, int weightIndex,
                                     boolean urgent, String tier, int days, int times, String petType) {
        List<Map<String, Object>> rows = new ArrayList<>();
        double total = 0;
        String note = "参考价已含基础保险与平台服务费，不含特殊需求（如代购物品、临时加夜）。";
        int km = distance(fromCity, toCity);
        weightIndex = Math.max(0, Math.min(3, weightIndex));
        days = Math.max(1, Math.min(90, days));
        times = Math.max(1, Math.min(60, times));

        switch (service) {
            case "ride" -> {
                double base = 168.0;
                double mileFee = km * 1.15;
                double weightFee = (base + mileFee) * (Catalog.WEIGHT_FACTOR[weightIndex] - 1);
                double safe = 20.0;
                double subtotal = base + mileFee + weightFee + safe;
                rows.add(row("起步价（含 10 公里）", money(base)));
                rows.add(row("里程费 · " + km + " 公里 × ¥1.15", money(mileFee)));
                rows.add(row("体重系数 · " + Catalog.WEIGHT_LABEL[weightIndex] + " ×" + Catalog.WEIGHT_FACTOR[weightIndex], money(weightFee)));
                rows.add(row("平台保障与保险", money(safe)));
                if (urgent) {
                    double extra = subtotal * 0.25;
                    rows.add(row("加急调度（当日发车）+25%", money(extra)));
                    subtotal += extra;
                }
                total = subtotal;
            }
            case "foster" -> {
                int baseDay = Catalog.FOSTER_TIERS.getOrDefault(tier, 108);
                boolean cat = "cat".equals(petType);
                double dayPrice = baseDay * (cat ? 0.85 : 1.0);
                double pickup = 60.0;
                total = dayPrice * days + pickup;
                String label = "寄养日价 · " + baseDay + " 元/天" + (cat ? "（猫 85 折）" : "");
                rows.add(row(label, money(dayPrice) + " × " + days + " 天"));
                rows.add(row("寄养天数", days + " 天"));
                rows.add(row("接送服务（可选）", money(pickup)));
                note = "连续寄养满 7 天按 95 折、满 15 天按 9 折结算，折扣在客服确认时体现。";
            }
            case "feed" -> {
                double per = 58.0;
                double traffic = 20.0;
                total = per * times + traffic;
                rows.add(row("单次上门 · ¥58", money(per) + " × " + times + " 次"));
                rows.add(row("交通补贴", money(traffic)));
                if (times >= 6) {
                    double off = total * 0.1;
                    total -= off;
                    rows.add(row("连续 6 次以上 9 折", "-" + money(off)));
                }
                note = "每只宠物每次上门 40 分钟起，多一只加 20 元。";
            }
            case "escort" -> {
                double base = 168.0;
                double mileFee = km * 1.6;
                double subtotal = base + mileFee;
                rows.add(row("起步价（含 8 公里）", money(base)));
                rows.add(row("里程费 · " + km + " 公里 × ¥1.6", money(mileFee)));
                if (urgent) {
                    double extra = subtotal * 0.3;
                    rows.add(row("半小时加急 +30%", money(extra)));
                    subtotal += extra;
                }
                total = subtotal;
                note = "接送范围限同城及相邻城市，跨省接送请选择专车托运。";
            }
            case "health" -> {
                rows.add(row("健康档案建档", "免费"));
                rows.add(row("疫苗 / 体检本转录", "¥30 / 次"));
                total = 0;
                note = "档案服务对平台订单免费开放，单独建档收取 30 元转录费。";
            }
            default -> {
                rows.add(row("托付保障", "按订单金额 3% 计费"));
                total = 0;
                note = "保障方案随订单自动附加，无需单独下单；如需提高保额请联系客服。";
            }
        }

        int totalInt = (int) Math.round(total);
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("service", service);
        result.put("distance_km", ("ride".equals(service) || "escort".equals(service)) ? km : 0);
        result.put("rows", rows);
        result.put("total", totalInt);
        result.put("total_text", totalInt != 0 ? money(totalInt) : "面议 / 免费");
        result.put("note", note);
        return result;
    }
}