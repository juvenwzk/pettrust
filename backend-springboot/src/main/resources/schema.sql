-- 宠信 PetTrust 数据库结构（MySQL 8，utf8mb4）
-- 所有语句均为幂等写法，Spring Boot 每次启动都会执行一次。

CREATE TABLE IF NOT EXISTS users (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    username      VARCHAR(20)  NOT NULL,
    nickname      VARCHAR(20)  NOT NULL,
    phone         VARCHAR(11)  NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    role          VARCHAR(16)  NOT NULL DEFAULT 'USER',
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_users_username (username),
    KEY idx_users_phone (phone)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sessions (
    token      VARCHAR(64) NOT NULL,
    user_id    BIGINT      NOT NULL,
    expires_at DATETIME    NOT NULL,
    created_at DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (token),
    KEY idx_sessions_user (user_id),
    KEY idx_sessions_expires (expires_at),
    CONSTRAINT fk_sessions_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS orders (
    id           VARCHAR(20)  NOT NULL,
    owner        VARCHAR(20)  NOT NULL,
    phone        VARCHAR(11)  NOT NULL,
    user_id      BIGINT       NULL,
    service_key  VARCHAR(16)  NOT NULL,
    service_name VARCHAR(30)  NOT NULL,
    pet_type     VARCHAR(10)  NOT NULL,
    breed        VARCHAR(30)  NOT NULL,
    weight       DECIMAL(5,1) NOT NULL,
    from_city    VARCHAR(20)  NOT NULL,
    to_city      VARCHAR(20)  NOT NULL,
    service_date DATE         NOT NULL COMMENT '接宠日期',
    status       VARCHAR(12)  NOT NULL DEFAULT '已预约',
    price        INT          NOT NULL DEFAULT 0,
    vaccine      VARCHAR(40)  NOT NULL DEFAULT '',
    note         VARCHAR(500) NOT NULL DEFAULT '',
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_orders_date (service_date),
    KEY idx_orders_service (service_key),
    KEY idx_orders_phone (phone),
    KEY idx_orders_user (user_id),
    KEY idx_orders_status (status)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS order_logs (
    id          BIGINT       NOT NULL AUTO_INCREMENT,
    order_id    VARCHAR(20)  NOT NULL,
    action      VARCHAR(30)  NOT NULL,
    from_status VARCHAR(12)  NOT NULL DEFAULT '',
    to_status   VARCHAR(12)  NOT NULL DEFAULT '',
    operator    VARCHAR(40)  NOT NULL DEFAULT '系统',
    note        VARCHAR(200) NOT NULL DEFAULT '',
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_logs_order (order_id),
    CONSTRAINT fk_logs_order FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS messages (
    id         BIGINT       NOT NULL AUTO_INCREMENT,
    name       VARCHAR(20)  NOT NULL,
    phone      VARCHAR(11)  NOT NULL,
    content    VARCHAR(500) NOT NULL,
    status     VARCHAR(16)  NOT NULL DEFAULT '未处理',
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_messages_status (status),
    KEY idx_messages_created (created_at)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;

-- 按日订单流水号：PT + yyMMdd + 4 位流水（从 0101 起），通过行锁保证并发下单不撞号
CREATE TABLE IF NOT EXISTS order_seq (
    day_prefix VARCHAR(8) NOT NULL,
    next_val   INT        NOT NULL,
    PRIMARY KEY (day_prefix)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_unicode_ci;