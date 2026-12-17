# 宠信 PetTrust · 宠物托运官网

> 课程项目《Web 开发技术项目设计》(J1602092) —— 宠物专车托运 / 家庭寄养 / 上门喂养 / 健康档案 / 门到门接送 / 托付保障

**Vue 2.7 + Vue Router 3 + jQuery 3 前端 + Spring Boot 3.3 + MySQL 8 后端**，前端无构建步骤，双击 `一键启动.bat` 即跑（自动找 JDK 17+、读数据库配置、缺 jar 自动用 Maven 打包、起服务、开浏览器）。
视觉参考 [chongbida.com](https://www.chongbida.com/) 与 [marjoballabani.me](https://marjoballabani.me/)：深色导航 + 新粗野主义（厚描边、硬投影、方格纸、高饱和块面）+ 全宽 Hero + 六宫格服务卡 + 最新订单表 + 多栏页脚。

## 技术栈

| 层 | 选型 |
| --- | --- |
| 后端 | Spring Boot 3.3.5（Java 17+）、Spring MVC、Spring JDBC `JdbcTemplate`、Bean Validation |
| 数据库 | MySQL 8（`orders` / `messages` / `users` / `sessions` 四张表，`schema.sql` 启动自动建表） |
| 前端 | Vue 2.7 + Vue Router 3（hash 模式）+ jQuery 3，无打包工具，直接由后端托管 `index.html` 与 `static/` |
| 构建 | Maven（`mvn -DskipTests package` → `backend-springboot/target/pettrust-server.jar`） |

## 一键启动

前置：装好 **JDK 17 或 21** 和 **MySQL 8**（服务在跑）。然后双击根目录 `一键启动.bat`：

1. 找 JDK 17+（`JAVA_HOME` → `C:\Program Files\Java` → PATH），打印识别到的版本
2. 读 `backend-springboot\mysql.env`（数据库地址/端口/账号/密码），没有就按 `root` + 空密码 + `127.0.0.1:3306` 试
3. 检查 `pettrust-server.jar`，没有就调本机 Maven 打包（首次要下依赖）
4. 选端口（8000 起，被占自动换 8001~8005），新开一个「宠信 PetTrust 后端」窗口跑服务，等健康检查通过后打开浏览器

- 页面：<http://127.0.0.1:8000/>　健康检查：<http://127.0.0.1:8000/api/health>（返回 `engine: spring-boot`）
- 停止：关闭标题为「宠信 PetTrust 后端」的窗口（日志同时写 `backend-springboot\server.log`）
- 演示账号：`kangcode` / `pt123456`（也可在 `/register` 自助注册）
- 首次启动会自动建库 `pettrust_app`、建四张表、写入 12 条演示订单与演示账号

数据库密码不对时，把 `backend-springboot\mysql.env.example` 复制成 `mysql.env` 填好：

```ini
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的密码
DB_NAME=pettrust_app
```

手动方式（调试用）：

```powershell
# 打包
cd backend-springboot
mvn -DskipTests package

# 运行（APP_ROOT 指向前端 index.html 所在目录）
java -jar target\pettrust-server.jar --server.port=8000 --app.root-dir=".."
```

## 项目结构

```
pettrust/
├─ 一键启动.bat              # 转发到 scripts/start.ps1
├─ index.html                # 应用外壳：<pt-header> + <router-view> + <pt-footer>
├─ static/
│  ├─ css/main.css           # 布局骨架与响应式
│  ├─ css/brutal.css         # 新粗野主义设计层（厚描边 / 硬投影 / 方格纸 / 高饱和块面）
│  └─ js/
│     ├─ data.js             # 图标、服务项目、城市里程、状态机、演示订单
│     ├─ china_map.js        # 中国地图底图路径数据（scripts/gen_china_map.py 生成）
│     ├─ util.js             # 金额/里程/脱敏/校验正则/接口数据映射
│     ├─ api.js              # jQuery.ajax 封装：请求、token、401 处理
│     ├─ components.js       # 顶栏/页脚/页头/服务卡/状态徽章/计数器/订单行/报价面板
│     ├─ views/              # 10 个路由视图组件
│     ├─ router.js           # 路由表（11 条 + 404）与标题切换
│     └─ app.js              # 全局总线、登录态、共享状态、v-reveal、启动引导
├─ backend-springboot/       # 主后端（Spring Boot 3.3 + MySQL 8）
│  ├─ pom.xml                # com.pettrust:pettrust-server:1.0.0
│  ├─ mysql.env.example      # 数据库连接模板（mysql.env 不入库）
│  └─ src/main/
│     ├─ java/com/pettrust/
│     │  ├─ PetTrustApplication.java
│     │  ├─ config/          # WebConfig（CORS、/static 映射、首页 no-cache）
│     │  ├─ web/             # PageController / CatalogController / OrderController / AuthController
│     │  ├─ service/         # OrderService / AuthService / PricingService / SeedRunner
│     │  ├─ repo/            # OrderRepository / AccountRepository（JdbcTemplate）
│     │  └─ support/         # Data（服务/城市/状态机/演示单）、Utils、ApiException、全局异常处理
│     └─ resources/
│        ├─ application.yml  # 端口、数据源、SQL 初始化、app.root-dir
│        └─ schema.sql       # orders / messages / users / sessions 建表
├─ scripts/
│  ├─ start.ps1              # 一键启动主逻辑（JDK 检测、读配置、打包、选端口、健康检查）
│  └─ gen_china_map.py       # 生成首页地图底图（中国 DataV + 周边国家 Natural Earth）
├─ backend/                  # 旧版 FastAPI 后端，仅留作开发痕迹对照，不再是主后端
└─ docs/                     # 启动指南 / 技术方案 / 验收对照 / 开发记录 / 期末设计报告
```

## 路由视图（11 条）

| 路径 | 视图 | 内容 |
| --- | --- | --- |
| `/` | 首页 | 轮播、快捷查询、六宫格服务卡、数据统计计数、五步流程、最新订单、实景图、评价 |
| `/about` | 关于宠信 | 品牌故事、三条承诺、团队与资质 |
| `/services` `/services/:key` | 服务项目 | 六项服务详情，按 `:key` 平滑定位并高亮 |
| `/price` | 价格查询 | 服务联动表单 + 即时报价明细（`POST /api/quote`，失败回退本地公式） |
| `/order` | 在线预约 | 10 字段表单、正则校验、提交落库、成功回执（脱敏手机号 + PT 单号） |
| `/records` | 托付记录 | 服务与关键词筛选、状态统计标签、**删除**（登录且手机号一致） |
| `/record/:id` | 托付详情 | 字段明细 + 五节点时间线 + **推进状态** + 删除 |
| `/contact` | 联系我们 | 四个联系方式卡、示意地图、留言表单（落库）、FAQ |
| `/login` `/register` | 登录 / 注册 | 正则校验、密码显隐、注册后自动登录、token 存 localStorage |
| `*` | 404 | 兜底页 |

## 接口（18 个）

`GET /api/health`、`/api/bootstrap`、`/api/services`、`/api/cities`、`/api/orders`、`/api/orders/{id}`、`/api/stats`
`POST /api/quote`、`/api/orders`、`/api/messages`、`/api/auth/register`、`/api/auth/login`、`/api/auth/logout`
`GET /api/auth/me`　`PATCH /api/orders/{id}/status`　`DELETE /api/orders/{id}`

- 全部数据来自 MySQL，改库即改页面，后端无硬编码业务数据（服务/城市/状态机是领域常量，定义在 `support/Data.java`）
- 状态机：已预约 → 已接宠 →（运输中 | 寄养中）→ 已送达 → 已完成，跳级返回 `409`
- 删除需 `Authorization: Bearer <token>`，且订单 `phone` 与账号手机号一致，否则 `403`
- 账号密码以「随机盐 + SHA-256」存 MySQL，登录返回 32 位 token（服务重启后仍有效）
- 统一错误体 `{"detail": "中文提示"}`，由 `GlobalExceptionHandler` 输出

详见 [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md)。

## 文档与验收

| 文档 | 内容 |
| --- | --- |
| [docs/00-启动与运行指南.md](docs/00-启动与运行指南.md) | 启动、演示动线、排错 |
| [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md) | 架构、数据表、接口、报价与校验规则 |
| [docs/02-验收对照-课程评分要求.md](docs/02-验收对照-课程评分要求.md) | **对照两份课程要求文档逐项核验** |
| [docs/03-开发记录-2026-12-17-重构.md](docs/03-开发记录-2026-12-17-重构.md) | 重构过程与踩坑记录（含 FastAPI → Spring Boot 迁移） |
| [docs/04-期末设计报告.md](docs/04-期末设计报告.md) | 需求分析、系统设计、实现要点、测试、分工 |

## 旧版说明

2026-12-17 之前是 Vue 2 + Vite + FastAPI + MySQL 的「上门托管平台」版本（15 路由 / 12 组件 / 6 张表），
源码已在重构中移除，文档归档在 `docs/archive-旧版Vue方案/`，代码可从历史 commit `91823b3` 取回：
`git checkout 91823b3 -- client server`

2026-12-20 把主后端从 FastAPI + SQLite 换成 Spring Boot 3 + MySQL（旧代码保留在 `backend/` 供对照），
接口路径、JSON 字段、状态机、报价公式、订单号规则全部保持不变，前端一行未改为适配后端。
