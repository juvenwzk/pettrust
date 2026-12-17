package com.pettrust.support;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 静态配置数据：服务项目、城市列表、状态机、时间线、初始演示订单。
 * 对应原 FastAPI 版的 seed_data.py —— 这类数据属于「运营配置」，随版本发布，不入库。
 */
public final class Data {

    private Data() {
    }

    public static final List<String> CITIES = List.of(
            "广州", "佛山", "东莞", "深圳", "珠海", "中山", "惠州", "汕头",
            "厦门", "南昌", "长沙", "武汉", "杭州", "上海", "成都", "西安", "北京");

    public static final List<Map<String, Object>> SERVICES = List.of(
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
                    "平台先行赔付、全程保险、协议留痕，出险 48 小时内启动理赔，责任可追溯。"));

    public static final List<String> STATUS_FLOW = List.of("已预约", "已接宠", "运输中", "已送达", "已完成");

    /** 每个状态允许流转到的下一批状态 */
    public static final Map<String, List<String>> STATUS_NEXT = Map.of(
            "已预约", List.of("已接宠"),
            "已接宠", List.of("运输中", "寄养中"),
            "运输中", List.of("已送达"),
            "寄养中", List.of("已送达"),
            "已送达", List.of("已完成"),
            "已完成", List.of());

    public static final List<Map<String, String>> TIMELINE_STEPS = List.of(
            step("预约受理", "客服已确认信息，等待接宠"),
            step("上门接宠", "完成健康检查与协议签署"),
            step("在途 / 在舍", "每两小时反馈状态"),
            step("送宠到家", "当面交接并复核健康"),
            step("订单完成", "健康快照已归档"));

    /** 初始演示订单：id, owner, phone, serviceKey, serviceName, petType, breed, weight, from, to, date, status, price, vaccine, note */
    public static final List<Object[]> SEED_ORDERS = List.of(
            order("PT2612170112", "李女士", "13800001112", "ride", "宠物专车托运", "犬", "金毛", 28, "广州·天河", "长沙·岳麓", "2026-12-17", "运输中", 868, "已完成全部疫苗", "怕生，需要单独隔间"),
            order("PT2612170109", "陈先生", "13800001109", "ride", "宠物专车托运", "猫", "布偶猫", 5, "深圳·南山", "上海·浦东", "2026-12-17", "已接宠", 1820, "已完成全部疫苗", "对鸡肉过敏"),
            order("PT2612160098", "周女士", "13800001098", "foster", "家庭式寄养", "犬", "柯基", 12, "东莞·南城", "东莞·南城", "2026-12-16", "寄养中", 324, "已完成全部疫苗", "每天需要遛两次"),
            order("PT2612160093", "吴先生", "13800001093", "feed", "上门喂养", "猫", "英短", 4, "广州·海珠", "广州·海珠", "2026-12-16", "已完成", 136, "已完成全部疫苗", "胆小，不要强抱"),
            order("PT2612150088", "黄女士", "13800001088", "ride", "宠物专车托运", "犬", "边牧", 19, "佛山·禅城", "武汉·江汉", "2026-12-15", "已送达", 1240, "部分完成", ""),
            order("PT2612150081", "张先生", "13800001081", "escort", "门到门接送", "犬", "泰迪", 6, "广州·越秀", "深圳·福田", "2026-12-15", "已完成", 168, "已完成全部疫苗", "送到宠物医院门口"),
            order("PT2612140076", "林女士", "13800001076", "foster", "家庭式寄养", "猫", "布偶猫", 5, "珠海·香洲", "珠海·香洲", "2026-12-14", "已完成", 648, "已完成全部疫苗", ""),
            order("PT2612140069", "何先生", "13800001069", "ride", "宠物专车托运", "犬", "拉布拉多", 31, "中山·石岐", "厦门·思明", "2026-12-14", "已送达", 1140, "已完成全部疫苗", "饭量大，需要加餐"),
            order("PT2612130061", "梁女士", "13800001061", "health", "宠物健康档案", "猫", "美短", 4, "广州·番禺", "广州·番禺", "2026-12-13", "已完成", 0, "已完成全部疫苗", "整理既往病历"),
            order("PT2612120055", "宋先生", "13800001055", "ride", "宠物专车托运", "犬", "柴犬", 11, "惠州·惠城", "南昌·西湖", "2026-12-12", "已完成", 1024, "已完成全部疫苗", ""),
            order("PT2612120048", "罗女士", "13800001048", "feed", "上门喂养", "猫", "金渐层", 5, "深圳·宝安", "深圳·宝安", "2026-12-12", "已完成", 194, "已完成全部疫苗", "需要浇花"),
            order("PT2612110042", "高先生", "13800001042", "ride", "宠物专车托运", "犬", "萨摩耶", 25, "广州·白云", "杭州·西湖", "2026-12-11", "已完成", 1710, "已完成全部疫苗", ""));

    public static Map<String, Object> serviceByKey(String key) {
        for (Map<String, Object> s : SERVICES) {
            if (s.get("key").equals(key)) {
                return s;
            }
        }
        return null;
    }

    private static Map<String, Object> service(String key, String name, String price, String brief) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("key", key);
        m.put("name", name);
        m.put("price", price);
        m.put("short", brief);
        return m;
    }

    private static Map<String, String> step(String title, String note) {
        Map<String, String> m = new LinkedHashMap<>();
        m.put("title", title);
        m.put("note", note);
        return m;
    }

    private static Object[] order(String id, String owner, String phone, String key, String name,
                                  String petType, String breed, double weight, String from, String to,
                                  String date, String status, int price, String vaccine, String note) {
        return new Object[]{id, owner, phone, key, name, petType, breed, weight, from, to, date, status, price, vaccine, note};
    }

    public static List<Map<String, Object>> copyServices() {
        return new ArrayList<>(SERVICES);
    }
}
