package com.pettrust;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * 宠信 PetTrust · SpringBoot + MySQL 后端入口。
 *
 * <p>启动后访问 http://127.0.0.1:8000 ，前端 index.html 由本服务托管；
 * 数据库连接信息见 application.yml，可用环境变量 DB_USER / DB_PASSWORD 覆盖。</p>
 */
@SpringBootApplication
public class PetTrustApplication {

    public static void main(String[] args) {
        SpringApplication.run(PetTrustApplication.class, args);
    }
}
