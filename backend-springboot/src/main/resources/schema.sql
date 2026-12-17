-- 宠信 PetTrust · MySQL 8 建表脚本
-- 全部使用 CREATE TABLE IF NOT EXISTS，可重复执行；种子数据由 SeedRunner 写入。

CREATE TABLE IF NOT EXISTS orders (
    id           VARCHAR(32)  NOT NULL COMMENT '订单号 PT + yymmdd + 4 位流水',
    owner        VARCHAR(50)  NOT NULL COMMENT '联系人',
    phone        VARCHAR(20)  NOT NULL COMMENT '手机号',
    user_id      BIGINT       NULL     COMMENT '下单账号，游客订单为空',
    service_key  VARCHAR(20)  NOT NULL COMMENT 'ride/foster/feed/health/escort/trust',
    service_name VARCHAR(50)  NOT NULL,
    pet_type     VARCHAR(20)  NOT NULL,
    breed        VARCHAR(50)  NOT NULL,
    weight       DOUBLE       NOT NULL COMMENT '公斤',
    from_city    VARCHAR(50)  NOT NULL,
    to_city      VARCHAR(50)  NOT NULL,
    `date`       VARCHAR(20)  NOT NULL COMMENT '接宠日期 YYYY-MM-DD',
    status       VARCHAR(20)  NOT NULL DEFAULT '已预约',
    price        INT          NOT NULL DEFAULT 0,
    vaccine      VARCHAR(100) DEFAULT '',
    note         VARCHAR(500) DEFAULT '',
    created_at   VARCHAR(30)  NOT NULL,
    PRIMARY KEY (id),
    KEY idx_orders_date (`date`),
    KEY idx_orders_service (service_key),
    KEY idx_orders_phone (phone)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT '预约订单';

CREATE TABLE IF NOT EXISTS messages (
    id         BIGINT       NOT NULL AUTO_INCREMENT,
    name       VARCHAR(50)  NOT NULL,
    phone      VARCHAR(20)  NOT NULL,
    content    VARCHAR(500) NOT NULL,
    created_at VARCHAR(30)  NOT NULL,
    PRIMARY KEY (id),
    KEY idx_messages_created (created_at)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT '留言';

CREATE TABLE IF NOT EXISTS users (
    id         BIGINT       NOT NULL AUTO_INCREMENT,
    username   VARCHAR(20)  NOT NULL,
    nickname   VARCHAR(20)  NOT NULL,
    phone      VARCHAR(20)  NOT NULL,
    pwd_hash   VARCHAR(64)  NOT NULL,
    salt       VARCHAR(32)  NOT NULL,
    created_at VARCHAR(30)  NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_users_username (username)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT '平台账号';

CREATE TABLE IF NOT EXISTS sessions (
    token      VARCHAR(64) NOT NULL,
    user_id    BIGINT      NOT NULL,
    created_at VARCHAR(30) NOT NULL,
    PRIMARY KEY (token),
    KEY idx_sessions_user (user_id)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT '登录态 token';
