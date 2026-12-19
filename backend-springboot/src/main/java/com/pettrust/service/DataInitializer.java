package com.pettrust.service;

import com.pettrust.dao.MessageDao;
import com.pettrust.dao.OrderDao;
import com.pettrust.dao.UserDao;
import com.pettrust.model.Order;
import com.pettrust.model.User;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.util.Arrays;
import java.util.List;

/**
 * 首次启动初始化：
 * - 演示账号：普通用户 kangcode / pt123456（王同学 13800138000）、调度管理员 admin / pt123456（调度中心 13900139000）
 * - 12 条历史演示订单 + 1 条演示账号名下订单（可直接体验「我的订单 / 取消 / 删除」）
 * - 2 条演示留言
 * 已有数据时不会重复写入。
 */
@Component
public class DataInitializer implements CommandLineRunner {

    private static final Logger log = LoggerFactory.getLogger(DataInitializer.class);

    private final UserDao userDao;
    private final OrderDao orderDao;
    private final MessageDao messageDao;
    private final PasswordEncoder encoder;

    public DataInitializer(UserDao userDao, OrderDao orderDao, MessageDao messageDao, PasswordEncoder encoder) {
        this.userDao = userDao;
        this.orderDao = orderDao;
        this.messageDao = messageDao;
        this.encoder = encoder;
    }

    private static class SeedOrder {
        private final String id;
        private final String owner;
        private final String phone;
        private final String serviceKey;
        private final String serviceName;
        private final String petType;
        private final String breed;
        private final double weight;
        private final String fromCity;
        private final String toCity;
        private final String date;
        private final String status;
        private final int price;
        private final String vaccine;
        private final String note;

        SeedOrder(String id, String owner, String phone, String serviceKey, String serviceName,
                  String petType, String breed, double weight, String fromCity, String toCity,
                  String date, String status, int price, String vaccine, String note) {
            this.id = id;
            this.owner = owner;
            this.phone = phone;
            this.serviceKey = serviceKey;
            this.serviceName = serviceName;
            this.petType = petType;
            this.breed = breed;
            this.weight = weight;
            this.fromCity = fromCity;
            this.toCity = toCity;
            this.date = date;
            this.status = status;
            this.price = price;
            this.vaccine = vaccine;
            this.note = note;
        }

        String id() { return id; }
        String owner() { return owner; }
        String phone() { return phone; }
        String serviceKey() { return serviceKey; }
        String serviceName() { return serviceName; }
        String petType() { return petType; }
        String breed() { return breed; }
        double weight() { return weight; }
        String fromCity() { return fromCity; }
        String toCity() { return toCity; }
        String date() { return date; }
        String status() { return status; }
        int price() { return price; }
        String vaccine() { return vaccine; }
        String note() { return note; }
    }

    @Override
    @Transactional
    public void run(String... args) {
        if (userDao.count() == 0) {
            userDao.insert("kangcode", "王同学", "13800138000", encoder.encode("pt123456"), "USER");
            userDao.insert("admin", "调度中心", "13900139000", encoder.encode("pt123456"), "ADMIN");
            log.info("已初始化演示账号：kangcode / pt123456（普通用户），admin / pt123456（调度管理员）");
        }
        long demoUserId = userDao.findByUsername("kangcode").map(User::id).orElse(0L);
        if (orderDao.countAll() == 0) {
            List<SeedOrder> seeds = Arrays.asList(
                    new SeedOrder("PT2612170112", "李女士", "13800001112", "ride", "宠物专车托运", "犬", "金毛", 28, "广州·天河", "长沙·岳麓", "2026-12-17", "运输中", 868, "已完成全部疫苗", "怕生，需要单独隔间"),
                    new SeedOrder("PT2612170109", "陈先生", "13800001109", "ride", "宠物专车托运", "猫", "布偶猫", 5, "深圳·南山", "上海·浦东", "2026-12-17", "已接宠", 1820, "已完成全部疫苗", "对鸡肉过敏"),
                    new SeedOrder("PT2612160098", "周女士", "13800001098", "foster", "家庭式寄养", "犬", "柯基", 12, "东莞·南城", "东莞·南城", "2026-12-16", "寄养中", 324, "已完成全部疫苗", "每天需要遛两次"),
                    new SeedOrder("PT2612160093", "吴先生", "13800001093", "feed", "上门喂养", "猫", "英短", 4, "广州·海珠", "广州·海珠", "2026-12-16", "已完成", 136, "已完成全部疫苗", "胆小，不要强抱"),
                    new SeedOrder("PT2612150088", "黄女士", "13800001088", "ride", "宠物专车托运", "犬", "边牧", 19, "佛山·禅城", "武汉·江汉", "2026-12-15", "已送达", 1240, "部分完成", ""),
                    new SeedOrder("PT2612150081", "张先生", "13800001081", "escort", "门到门接送", "犬", "泰迪", 6, "广州·越秀", "深圳·福田", "2026-12-15", "已完成", 168, "已完成全部疫苗", "送到宠物医院门口"),
                    new SeedOrder("PT2612140076", "林女士", "13800001076", "foster", "家庭式寄养", "猫", "布偶猫", 5, "珠海·香洲", "珠海·香洲", "2026-12-14", "已完成", 648, "已完成全部疫苗", ""),
                    new SeedOrder("PT2612140069", "何先生", "13800001069", "ride", "宠物专车托运", "犬", "拉布拉多", 31, "中山·石岐", "厦门·思明", "2026-12-14", "已送达", 1140, "已完成全部疫苗", "饭量大，需要加餐"),
                    new SeedOrder("PT2612130061", "梁女士", "13800001061", "health", "宠物健康档案", "猫", "美短", 4, "广州·番禺", "广州·番禺", "2026-12-13", "已完成", 0, "已完成全部疫苗", "整理既往病历"),
                    new SeedOrder("PT2612120055", "宋先生", "13800001055", "ride", "宠物专车托运", "犬", "柴犬", 11, "惠州·惠城", "南昌·西湖", "2026-12-12", "已完成", 1024, "已完成全部疫苗", ""),
                    new SeedOrder("PT2612120048", "罗女士", "13800001048", "feed", "上门喂养", "猫", "金渐层", 5, "深圳·宝安", "深圳·宝安", "2026-12-12", "已完成", 194, "已完成全部疫苗", "需要浇花"),
                    new SeedOrder("PT2612110042", "高先生", "13800001042", "ride", "宠物专车托运", "犬", "萨摩耶", 25, "广州·白云", "杭州·西湖", "2026-12-11", "已完成", 1710, "已完成全部疫苗", "")
            );
            for (SeedOrder s : seeds) {
                orderDao.insert(new Order(s.id(), s.owner(), s.phone(), null, s.serviceKey(), s.serviceName(),
                        s.petType(), s.breed(), s.weight(), s.fromCity(), s.toCity(), s.date(), s.status(),
                        s.price(), s.vaccine(), s.note(), ""));
            }
            if (demoUserId > 0) {
                // 演示账号名下的订单：广州 → 深圳（135 km）、12kg 柯基，按报价规则 168+155.25+48.49+20 ≈ 392 元
                orderDao.insert(new Order("PT2612200101", "王同学", "13800138000", demoUserId, "ride", "宠物专车托运",
                        "犬", "柯基", 12, "广州", "深圳", "2026-12-20", "已预约", 392,
                        "已完成全部疫苗", "演示账号的示例订单，可直接体验取消与删除", ""));
            }
            log.info("已初始化 {} 条演示订单", orderDao.countAll());
        }
        if (messageDao.countAll() == 0) {
            messageDao.insert("刘女士", "13800002201", "想咨询春节期间广州到成都的专车托运，一只金毛 28 公斤，大概多少钱？");
            long second = messageDao.insert("何先生", "13800002202", "家里两只猫，需要上门喂养 5 天，天河区，希望安排女喂养师。");
            messageDao.updateStatus(second, "已处理");
            log.info("已初始化演示留言");
        }
    }
}