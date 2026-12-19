package com.pettrust.catalog;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** 静态配置：服务项目、城市里程表、状态机与时间线。 */
public final class Catalog {

    private Catalog() {
    }

    public static final List<String> CITIES = Collections.unmodifiableList(Arrays.asList(
            "广州", "佛山", "东莞", "深圳", "珠海", "中山", "惠州", "汕头",
            "厦门", "南昌", "长沙", "武汉", "杭州", "上海", "成都", "西安", "北京"));

    public static final Map<String, Integer> CITY_KM = new LinkedHashMap<>();

    static {
        int[] km = {0, 28, 68, 135, 155, 88, 145, 390, 640, 780, 690, 980, 1330, 1440, 1850, 1980, 2120};
        for (int i = 0; i < CITIES.size(); i++) {
            CITY_KM.put(CITIES.get(i), km[i]);
        }
    }

    private static Map<String, Object> service(String key, String name, String price, String shortDesc) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("key", key);
        m.put("name", name);
        m.put("price", price);
        m.put("short", shortDesc);
        return m;
    }

    public static final List<Map<String, Object>> SERVICES = Collections.unmodifiableList(Arrays.asList(
            service("ride", "宠物专车托运", "168 元起 + 里程",
                    "全程空调商务专车，一宠一隔间，专人跟车，GPS 全程可视，中途每两小时喂水查看。"),
            service("foster", "家庭式寄养", "78 元/天起",
                    "只接面审与家访通过的寄养家庭，一屋一宠，每日照片视频日报，猫犬分开安置。"),
            service("feed", "上门喂养", "58 元/次起",
                    "喂养师持证上门，喂食换水、铲屎清洁、陪玩遛弯，全程录像上传，猫咪不必换环境。"),
            service("health", "宠物健康档案", "免费建档",
                    "疫苗、驱虫、体检、既往病史统一托管，跨门店跨医院可查，接宠前先看病历。"),
            service("escort", "门到门接送", "168 元起",
                    "医院、美容、机场、车站门到门接送，固定司机与固定路线，接送全程可追踪。"),
            service("trust", "托付保障", "按单计费",
                    "平台先行赔付、全程保险、协议留痕，出险 48 小时内启动理赔，责任可追溯。")));

    public static final double[] WEIGHT_FACTOR = {1.0, 1.15, 1.32, 1.55};
    public static final String[] WEIGHT_LABEL = {"5 公斤以内", "5 - 15 公斤", "15 - 30 公斤", "30 公斤以上"};

    public static final Map<String, Integer> FOSTER_TIERS;
    public static final List<String> STATUS_FLOW = Collections.unmodifiableList(
            Arrays.asList("已预约", "已接宠", "运输中", "已送达", "已完成"));
    public static final String STATUS_CANCELLED = "已取消";

    /** 每个状态允许流转到的下一批状态（含用户取消分支）。 */
    public static final Map<String, List<String>> STATUS_NEXT;

    static {
        Map<String, Integer> tiers = new LinkedHashMap<>();
        tiers.put("78", 78);
        tiers.put("108", 108);
        tiers.put("158", 158);
        FOSTER_TIERS = Collections.unmodifiableMap(tiers);

        Map<String, List<String>> next = new LinkedHashMap<>();
        next.put("已预约", Arrays.asList("已接宠", "已取消"));
        next.put("已接宠", Arrays.asList("运输中", "寄养中"));
        next.put("运输中", Collections.singletonList("已送达"));
        next.put("寄养中", Collections.singletonList("已送达"));
        next.put("已送达", Collections.singletonList("已完成"));
        next.put("已完成", Collections.<String>emptyList());
        next.put("已取消", Collections.<String>emptyList());
        STATUS_NEXT = Collections.unmodifiableMap(next);
    }

    private static Map<String, String> step(String title, String note) {
        Map<String, String> m = new LinkedHashMap<>();
        m.put("title", title);
        m.put("note", note);
        return m;
    }

    public static final List<Map<String, String>> TIMELINE_STEPS = Collections.unmodifiableList(Arrays.asList(
            step("预约受理", "客服已确认信息，等待接宠"),
            step("上门接宠", "完成健康检查与协议签署"),
            step("在途 / 在舍", "每两小时反馈状态"),
            step("送宠到家", "当面交接并复核健康"),
            step("订单完成", "健康快照已归档")));

    public static Optional<Map<String, Object>> serviceByKey(String key) {
        if (key == null) {
            return Optional.empty();
        }
        for (Map<String, Object> s : SERVICES) {
            if (key.equals(s.get("key"))) {
                return Optional.of(s);
            }
        }
        return Optional.empty();
    }

    /** 调度可以推进的前向状态（不包含取消分支）。 */
    public static List<String> nextForward(String status) {
        List<String> list = STATUS_NEXT.getOrDefault(status, Collections.<String>emptyList());
        List<String> forward = new ArrayList<>();
        for (String s : list) {
            if (!STATUS_CANCELLED.equals(s)) {
                forward.add(s);
            }
        }
        return forward;
    }

    /** 订单正在服务中（不可取消、不可删除）的状态。 */
    public static final List<String> ACTIVE_STATUSES = Collections.unmodifiableList(
            Arrays.asList("已接宠", "运输中", "寄养中", "已送达"));
}