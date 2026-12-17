# 开发记录 · 后端从 FastAPI + SQLite 迁到 Spring Boot 3 + MySQL

日期：2026-12-20　范围：只换后端，前端（`index.html` + `static/`）一行没动

## 1 为什么要迁

12-17 那版为了让作业「双击就能跑」，后端选了 FastAPI + SQLite，好处是零依赖，坏处是：
技术栈偏脚本、没有分层、数据落在单文件里，答辩时讲「工程能力」撑不起来，也和课程里讲的 Java Web / 数据库设计脱节。
这一轮把后端换成 Spring Boot 3.3 + MySQL 8，契约（接口路径、JSON 字段、状态机、报价公式、单号规则）全部保持不变，
这样前端不需要改动，也保证之前验收过的功能不会退化。

## 2 迁移前后对照

| 维度 | 迁移前（`backend/`） | 迁移后（`backend-springboot/`） |
| --- | --- | --- |
| 语言 / 运行时 | Python 3.13 + FastAPI | Java 17 编译、JDK 21 运行 + Spring Boot 3.3.5 |
| 分层 | `app.py` 路由 + `db.py` 数据 + `pricing.py` 算价 | `web` / `service` / `repo` / `support` 四层 |
| 数据访问 | `sqlite3` 手写 SQL | `JdbcTemplate` + `RowMapper`，SQL 全走 `?` 占位符 |
| 数据库 | 单文件 `backend/petturst.db` | MySQL 8 库 `pettrust_app`，四张表，utf8mb4 + 索引 |
| 建表 / 种子 | `db.init_db()` | `schema.sql`（启动执行）+ `SeedRunner`（ApplicationRunner） |
| 参数校验 | Pydantic model | `AuthService` / `OrderService` 正则与 `Utils.requireLen`，失败抛 `ApiException(422)` |
| 错误输出 | FastAPI `HTTPException` | `GlobalExceptionHandler` 统一 `{"detail": "中文提示"}` |
| 静态托管 | `StaticFiles` | `PageController` 返回 `FileSystemResource` + `WebConfig` 资源映射 |
| 启动 | `python -m uvicorn app:app` | `java -jar pettrust-server.jar`，由 `scripts/start.ps1` 负责准备环境 |

## 3 代码结构

```
backend-springboot/
├─ pom.xml                       # spring-boot-starter-web / jdbc / mysql-connector-j
├─ mysql.env.example             # DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME
└─ src/main/
   ├─ java/com/pettrust/
   │  ├─ PetTrustApplication.java
   │  ├─ config/WebConfig.java          # CORS、/static 与 /assets 映射、首页 no-cache
   │  ├─ web/PageController.java        # GET / 、/index.html
   │  ├─ web/CatalogController.java     # health（带 engine 字段）/ bootstrap / services / cities / stats / quote
   │  ├─ web/OrderController.java       # 列表、详情、下单、状态推进、删除
   │  ├─ web/AuthController.java        # 注册、登录、退出、me、留言
   │  ├─ service/OrderService.java      # 单号生成、时间线、状态机、归属校验
   │  ├─ service/AuthService.java       # 盐 + SHA-256、token、requireUser
   │  ├─ service/PricingService.java    # 里程/体重/天数/次数报价
   │  ├─ service/SeedRunner.java        # 首启写 12 单与演示账号
   │  ├─ repo/OrderRepository.java      # orders
   │  ├─ repo/AccountRepository.java    # users / sessions / messages
   │  └─ support/                       # Data / Utils / ApiException / GlobalExceptionHandler
   └─ resources/
      ├─ application.yml               # 端口、数据源、SQL 初始化、app.root-dir
      └─ schema.sql                    # 四张表
```

## 4 迁移中的几个坑

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 首页返回「找不到 index.html，当前 app.root-dir=…\Desktop」 | `application.yml` 默认 `app.root-dir: ..`，一键启动的 java 工作目录就是项目根，`..` 便指到了桌面 | `start.ps1` 里 `$env:APP_ROOT=$root`，并给 java 追加 `--app.root-dir="<项目根>"` 双保险 |
| 一键启动脚本报「找不到 JDK 17+」，但机器上有 JDK 21 | PowerShell 5.1 下 `java -version` 写 stderr，配合 `$ErrorActionPreference='Stop'` 会抛异常被 `catch` 吞掉，版本恒为 0 | 抽 `Get-JavaVersionText`，内部临时把 `$ErrorActionPreference` 放宽为 `Continue` 再取输出 |
| 脚本把 8000 端口上的旧 FastAPI 服务当成「自己的后端」直接复用 | 旧服务 `/api/health` 也返回 `service: petturst-api` | health 增加 `engine: spring-boot`，脚本只认这一条 |
| 表格里体重显示 `28.0` | MySQL `DOUBLE` 直出带小数 | `Utils.tidy()` 对整数去 `.0`，与前端显示口径一致 |
| `bat` 里写中文逻辑一堆 `'PetTrust' 不是内部或外部命令` | bat 用 GBK，脚本里又混了 LF 换行与中文 | bat 只保留 4 行 ASCII（`chcp 65001` + 转发 `scripts/start.ps1`），逻辑全放 ps1（UTF-8 带 BOM，否则 PS 5.1 中文乱码） |

## 5 实测证据（2026-12-20，后端跑在 8001，MySQL 实例 3307 做隔离验证）

- `GET /api/health` → `{"ok":true,"service":"petturst-api","engine":"spring-boot",...}`
- `GET /api/bootstrap` → 6 个服务、17 个城市、12 条订单（全部来自 MySQL，删库即空）
- `POST /api/quote` 广州→长沙 690 km、5-15kg → `total=1126`，`¥1,126`
- 未登录 `POST /api/orders` → `401 {"detail":"登录状态已失效，请重新登录"}`
- 登录后下单 → `PT2612200101`；请求里伪造的「冒名联系人 / 13900000000」被服务端改成账号信息
- `?service=foster` 筛选 → 3 条；总数 13
- 状态推进「已预约→已接宠」`200`；「已预约→已完成」`409`
- 删除自己 `200`、删他人 `403`、留言 `201`、`/api/stats` → `orders=12, messages=1, cities_touched=12`
- 首页与托付记录页截图：新粗野主义版式正常，12 条真实数据，服务筛选与状态标签正常

## 6 怎么跑

见 [00-启动与运行指南.md](00-启动与运行指南.md)。一句话版本：装好 JDK 17+ 与 MySQL 8，
把 `backend-springboot/mysql.env.example` 复制成 `mysql.env` 填上密码，双击 `一键启动.bat`。
