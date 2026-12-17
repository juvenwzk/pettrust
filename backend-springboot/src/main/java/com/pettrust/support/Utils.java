package com.pettrust.support;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.LinkedHashMap;
import java.util.Map;

/** 通用小工具：取参数、时间格式、数字美化。 */
public final class Utils {

    public static final ZoneId ZONE = ZoneId.of("Asia/Shanghai");
    private static final DateTimeFormatter ISO_SECONDS = DateTimeFormatter.ofPattern("yyyy-MM-dd'T'HH:mm:ss");
    private static final DateTimeFormatter DATE = DateTimeFormatter.ofPattern("yyyy-MM-dd");

    private Utils() {
    }

    public static String now() {
        return LocalDateTime.now(ZONE).format(ISO_SECONDS);
    }

    public static String today() {
        return LocalDate.now(ZONE).format(DATE);
    }

    /** JSON 里的数字保持「整数不带小数点」：28.0 -> 28，5.5 -> 5.5 */
    public static Number tidy(Number n) {
        if (n == null) {
            return 0;
        }
        double v = n.doubleValue();
        if (v == Math.rint(v) && Math.abs(v) < 1000000000d) {
            return (long) v;
        }
        return v;
    }

    public static String str(Map<String, Object> body, String key, String def) {
        if (body == null) {
            return def;
        }
        Object v = body.get(key);
        if (v == null) {
            return def;
        }
        String s = String.valueOf(v).trim();
        return s.isEmpty() ? def : s;
    }

    public static int intOf(Map<String, Object> body, String key, int def) {
        if (body == null || body.get(key) == null) {
            return def;
        }
        Object v = body.get(key);
        if (v instanceof Number n) {
            return n.intValue();
        }
        try {
            return (int) Double.parseDouble(String.valueOf(v).trim());
        } catch (NumberFormatException e) {
            throw ApiException.invalid("参数 " + key + " 需要是数字");
        }
    }

    public static double doubleOf(Map<String, Object> body, String key, double def) {
        if (body == null || body.get(key) == null) {
            return def;
        }
        Object v = body.get(key);
        if (v instanceof Number n) {
            return n.doubleValue();
        }
        String s = String.valueOf(v).trim();
        if (s.isEmpty()) {
            return def;
        }
        try {
            return Double.parseDouble(s);
        } catch (NumberFormatException e) {
            throw ApiException.invalid("参数 " + key + " 需要是数字");
        }
    }

    public static boolean boolOf(Map<String, Object> body, String key) {
        if (body == null || body.get(key) == null) {
            return false;
        }
        Object v = body.get(key);
        if (v instanceof Boolean b) {
            return b;
        }
        String s = String.valueOf(v).trim();
        return "true".equalsIgnoreCase(s) || "1".equals(s) || "是".equals(s);
    }

    /** 校验字符串长度，超范围抛 422 */
    public static String requireLen(String value, int min, int max, String label) {
        String v = value == null ? "" : value.trim();
        if (v.length() < min || v.length() > max) {
            throw ApiException.invalid(label + "长度需要在 " + min + " - " + max + " 个字符之间");
        }
        return v;
    }

    public static Map<String, Object> map(Object... kv) {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i + 1 < kv.length; i += 2) {
            m.put(String.valueOf(kv[i]), kv[i + 1]);
        }
        return m;
    }
}
