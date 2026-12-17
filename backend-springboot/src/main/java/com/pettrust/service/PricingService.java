package com.pettrust.service;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 报价规则：与原 pricing.py 完全一致，服务端为准，前端只负责展示明细。
 * 金额单位：人民币元。
 */
@org.springframework.stereotype.Service
public class PricingService {

    private static final Map<String, Integer> CITY_KM = new LinkedHashMap<>();
    private static final double[] WEIGHT_FACTOR = {1.0, 1.15, 1.32, 1.55};
    private static final String[] WEIGHT_LABEL = {"5 公斤以内", "5 - 15 公斤", "15 - 30 公斤", "30 公斤以上"};
    private static final Map<String, Integer> FOSTER_TIERS = Map.of("78", 78, "108", 108, "158", 158);

    static {
        CITY_KM.put("广州", 0);
        CITY_KM.put("佛山", 28);
        CITY_KM.put("东莞", 68);
        CITY_KM.put("深圳", 135);
        CITY_KM.put("珠海", 155);
        CITY_KM.put("中山", 88);
        CITY_KM.put("惠州", 145);
        CITY_KM.put("汕头", 390);
        CITY_KM.put("厦门", 640);
        CITY_KM.put("南昌", 780);
        CITY_KM.put("长沙", 690);
        CITY_KM.put("武汉", 980);
        CITY_KM.put("杭州", 1330);
        CITY_KM.put("上海", 1440);
        CITY_KM.put("成都", 1850);
        CITY_KM.put("西安", 1980);
        CITY_KM.put("北京", 2120);
    }

    /** 同城按 24 公里起步，跨城按城市里程表差值估算 */
    public int distance(String from, String to) {
        if (from == null || to == null || from.isBlank() || to.isBlank()) {
            return 0;
        }
        if (from.equals(to)) {
            return 24;
        }
        return Math.abs(CITY_KM.getOrDefault(from, 0) - CITY_KM.getOrDefault(to, 0));
    }

    public static String money(double value) {
        return "¥" + String.format("%,d", Math.round(value));
    }

    /** 体重档位：<=5kg 0 档，<=15kg 1 档，<=30kg 2 档，其余 3 档 */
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

    public Map<String, Object> quote(String service, String fromCity, String toCity, int weightIndex,
                                     boolean urgent, String tier, int days, int times, String petType) {
        List<Map<String, Object>> rows = new ArrayList<>();
        double total = 0;
        String note = "参考价已含基础保险与平台服务费，不含特殊需求（如代购物品、临时加夜）。";
        int km = distance(fromCity, toCity);
        int w = Math.max(0, Math.min(3, weightIndex));
        int d = Math.max(1, Math.min(90, days));
        int t = Math.max(1, Math.min(60, times));

        switch (service) {
            case "ride" -> {
                double base = 168.0;
                double mile = km * 1.15;
                double weightFee = (base + mile) * (WEIGHT_FACTOR[w] - 1);
                double safe = 20.0;
                double subtotal = base + mile + weightFee + safe;
                rows.add(row("起步价（含 10 公里）", money(base)));
                rows.add(row("里程费 · " + km + " 公里 × ¥1.15", money(mile)));
                rows.add(row("体重系数 · " + WEIGHT_LABEL[w] + " ×" + WEIGHT_FACTOR[w], money(weightFee)));
                rows.add(row("平台保障与保险", money(safe)));
                if (urgent) {
                    double extra = subtotal * 0.25;
                    rows.add(row("加急调度（当日发车）+25%", money(extra)));
                    subtotal += extra;
                }
                total = subtotal;
            }
            case "foster" -> {
                int dayPriceBase = FOSTER_TIERS.getOrDefault(String.valueOf(tier), 108);
                double dayPrice = dayPriceBase * ("cat".equals(petType) ? 0.85 : 1.0);
                double pickup = 60.0;
                total = dayPrice * d + pickup;
                String label = "寄养日价 · " + dayPriceBase + " 元/天" + ("cat".equals(petType) ? "（猫 85 折）" : "");
                rows.add(row(label, money(dayPrice) + " × " + d + " 天"));
                rows.add(row("寄养天数", d + " 天"));
                rows.add(row("接送服务（可选）", money(pickup)));
                note = "连续寄养满 7 天按 95 折、满 15 天按 9 折结算，折扣在客服确认时体现。";
            }
            case "feed" -> {
                double per = 58.0;
                double traffic = 20.0;
                total = per * t + traffic;
                rows.add(row("单次上门 · ¥58", money(per) + " × " + t + " 次"));
                rows.add(row("交通补贴", money(traffic)));
                if (t >= 6) {
                    double off = total * 0.1;
                    total -= off;
                    rows.add(row("连续 6 次以上 9 折", "-" + money(off)));
                }
                note = "每只宠物每次上门 40 分钟起，多一只加 20 元。";
            }
            case "escort" -> {
                double base = 168.0;
                double mile = km * 1.6;
                double subtotal = base + mile;
                rows.add(row("起步价（含 8 公里）", money(base)));
                rows.add(row("里程费 · " + km + " 公里 × ¥1.6", money(mile)));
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

        Map<String, Object> out = new LinkedHashMap<>();
        out.put("service", service);
        out.put("distance_km", ("ride".equals(service) || "escort".equals(service)) ? km : 0);
        out.put("rows", rows);
        out.put("total", (int) Math.round(total));
        out.put("total_text", total > 0 ? money(total) : "面议 / 免费");
        out.put("note", note);
        return out;
    }

    private Map<String, Object> row(String label, String value) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("label", label);
        m.put("value", value);
        return m;
    }
}
