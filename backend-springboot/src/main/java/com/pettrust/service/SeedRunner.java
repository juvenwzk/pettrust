package com.pettrust.service;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import com.pettrust.repo.AccountRepository;
import com.pettrust.support.Data;
import com.pettrust.support.Utils;

/** 首次启动写演示数据：12 条订单 + 演示账号 kangcode / pt123456。 */
@Component
public class SeedRunner implements ApplicationRunner {

    private static final Logger LOG = LoggerFactory.getLogger(SeedRunner.class);

    private final JdbcTemplate jdbc;
    private final AccountRepository accounts;

    public SeedRunner(JdbcTemplate jdbc, AccountRepository accounts) {
        this.jdbc = jdbc;
        this.accounts = accounts;
    }

    @Override
    public void run(ApplicationArguments args) {
        seedOrders();
        seedDemoUser();
    }

    private void seedOrders() {
        Integer count = jdbc.queryForObject("SELECT COUNT(*) FROM orders", Integer.class);
        if (count != null && count > 0) {
            return;
        }
        String sql = "INSERT INTO orders (id, owner, phone, user_id, service_key, service_name, pet_type, breed, "
                + "weight, from_city, to_city, `date`, status, price, vaccine, note, created_at) "
                + "VALUES (?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        String now = Utils.now();
        for (Object[] o : Data.SEED_ORDERS) {
            jdbc.update(sql,
                    o[0], o[1], o[2],              // id / owner / phone
                    o[3], o[4], o[5], o[6], o[7],  // service_key / service_name / pet_type / breed / weight
                    o[8], o[9],                    // from_city / to_city
                    o[10], o[11], o[12],           // date / status / price
                    o[13], o[14],                  // vaccine / note
                    now);                          // created_at
        }
        LOG.info("已写入 {} 条演示订单", Data.SEED_ORDERS.size());
    }

    private void seedDemoUser() {
        Integer users = jdbc.queryForObject("SELECT COUNT(*) FROM users", Integer.class);
        if (users != null && users > 0) {
            return;
        }
        String salt = AuthService.randomHex(8);
        accounts.createUser("kangcode", "王同学", "13800138000",
                AuthService.hash("pt123456", salt), salt);
        LOG.info("已创建演示账号 kangcode / pt123456");
    }
}
