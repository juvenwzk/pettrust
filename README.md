# 宠信 PetTrust · 宠物托运与托付服务平台

> 课程项目《Web 开发技术项目设计》(J1602092) —— 宠物专车托运 / 家庭式寄养 / 上门喂养 / 宠物健康档案 / 门到门接送 / 托付保障

**Spring Boot 3.3.5 + MySQL 8 + Vue 3.5 + Vite 5 + Vue Router 4 + Pinia + Axios**。

- 后端：Spring Boot 3.3.5（Java 17，Maven），内嵌 Tomcat，同时托管构建后的前端静态页面，一个 jar 即可运行
- 数据库：MySQL 8，首次启动自动建库（`pettrust_db`）、幂等建表并写入演示账号与 13 条演示订单
- 前端：Vue 3 组合式/选项式混编、Vue Router 4（hash 模式）、Pinia 状态管理、Axios 统一请求层，Vite 构建产物直接输出到后端 `static` 目录
- 业务：登录注册（BCrypt + Bearer 会话 + 登录限速）、服务端报价、下单（服务端重算价格与归属）、服务端分页/搜索/脱敏、订单状态机（乐观锁 + 流转日志）、取消/删除权限、客户留言与调度后台（订单状态推进 + 留言处理）

## 一键启动（Windows）

双击根目录 `一键启动.bat`，会自动：

1. 检查本机 MySQL 服务（默认 `127.0.0.1:3306`，账号 `root / 123456`，库名 `pettrust_db`；可用环境变量 `DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME` 覆盖）
2. 查找 JDK 17+（实测 JDK 21）
3. 如果 `backend-springboot/target/pettrust-server.jar` 不存在，使用 `mvnw.cmd`（Maven Wrapper 3.9.16）自动打包
4. 在 8080~8085 中选择空闲端口启动 Spring Boot，轮询 `/api/health` 就绪后打开浏览器

- 页面：<http://127.0.0.1:8080/>　调度后台：<http://127.0.0.1:8080/#/admin>　健康检查：<http://127.0.0.1:8080/api/health>
- 停止：关闭标题为「宠信 PetTrust 后端 - 关闭本窗口即停止服务」的窗口
- 演示账号：
  - 普通用户 `kangcode / pt123456`（王同学，13800138000）
  - 调度管理员 `admin / pt123456`（调度中心，13900139000）

手动启动：

```powershell
# 1) 后端（首次打包）
cd backend-springboot
.\mvnw.cmd -DskipTests package
# 2) 启动（默认连接 127.0.0.1:3306 / root / 123456，数据库 pettrust_db）
java -jar target\pettrust-server.jar --server.port=8080

# 前端开发模式（可选，修改页面时用；Vite 代理 /api 到 127.0.0.1:8080）
cd frontend
npm install
npm run dev        # http://127.0.0.1:5173/#/
npm run build      # 输出到 backend-springboot/src/main/resources/static
```

## 项目结构

```
pettrust/
├─ 一键启动.bat                    # 启动入口（纯 ASCII 包装器，调用 scripts/start.ps1）
├─ scripts/
│  ├─ start.ps1                    # 检查 MySQL / JDK 17+ / 打包 jar / 选端口 / 等健康检查 / 开浏览器
│  └─ gen_china_map.py             # 生成首页地图数据 → frontend/src/data/chinaMap.js
├─ backend-springboot/             # Spring Boot 3.3.5 + MySQL 8 后端（Maven）
│  ├─ pom.xml
│  ├─ mvnw / mvnw.cmd / .mvn/      # Maven Wrapper（3.9.16）
│  └─ src/
│     ├─ main/java/com/pettrust/
│     │  ├─ PetTrustApplication.java
│     │  ├─ catalog/Catalog.java           # 服务目录、17 城里程、状态机、时间线
│     │  ├─ common/                        # ApiException + 全局异常处理（中文 detail）
│     │  ├─ config/                        # 鉴权拦截器、@RequireLogin/@RequireAdmin、CORS、登录参数解析
│     │  ├─ controller/                    # Public / Auth / Order / Admin 控制器
│     │  ├─ dao/                           # Spring JDBC 数据访问（users/sessions/orders/order_logs/messages）
│     │  ├─ dto/                           # 入参 record + Bean Validation 中文校验消息
│     │  ├─ model/                         # User / Order / Message / OrderLog
│     │  └─ service/                       # Pricing / Auth / LoginAttempt / Order / Message / DataInitializer
│     ├─ main/resources/
│     │  ├─ application.yml                # 端口 8080，数据源可用环境变量覆盖
│     │  ├─ schema.sql                     # 6 张表，幂等建表
│     │  └─ static/                        # 前端 npm run build 产物（已随仓库提交，直接可运行）
│     └─ test/java/.../PricingServiceTest.java  # 6 个报价单元测试
├─ frontend/                       # Vue 3.5 + Vite 5 前端工程
│  ├─ vite.config.js               # 构建输出到 ../backend-springboot/src/main/resources/static，@ → src
│  ├─ public/img/pets/ + favicon.svg
│  └─ src/
│     ├─ main.js / App.vue
│     ├─ api/{http,index}.js       # Axios 实例（Bearer、统一错误、401 派发事件）+ 接口封装
│     ├─ stores/{auth,app}.js      # Pinia：登录态（pt_token/pt_user）、首屏与统计
│     ├─ router/index.js           # 12 个页面 + 404，/admin 需 ADMIN 守卫
│     ├─ views/                    # 12 个视图组件
│     ├─ components/               # 8 个全局组件（pt-header 等）
│     ├─ data/{siteData,chinaMap}.js
│     ├─ utils/{format,toast,bus}.js
│     └─ styles/{main,brutal}.css  # 原样式 + Vue 3 过渡类
└─ docs/                           # 启动指南 / 技术方案 / 验收对照 / 开发记录 / 期末设计报告
```

## 页面与路由（12 个页面 + 404）

| 路径 | 视图 | 内容 |
| --- | --- | --- |
| `/` | 首页 | 轮播、快捷查询、六宫格服务卡、中国地图数据、数字统计、五步流程、最新订单、实景、评价 |
| `/about` | 关于宠信 | 品牌故事、三条承诺、团队与资质 |
| `/services` `/services/:key` | 服务项目 | 六项服务详情，按 `:key` 平滑定位并高亮 |
| `/price` | 价格查询 | 联动表单 + 调用 `POST /api/quote` 展示服务端报价明细（登录后自动算价） |
| `/order` | 在线预约 | 11 字段表单、正则校验、提交落库、成功回执（PT 单号 + 预估价） |
| `/records` | 托付记录 | 服务/状态/关键词筛选（服务端分页）、状态标签、只看我的订单、取消/删除 |
| `/record/:id` | 托付详情 | 字段明细 + 五节点时间线 + 流转日志 + 管理员推进状态 + 取消 + 删除 |
| `/contact` | 联系我们 | 联系方式卡、示意地图、留言表单（落库）、FAQ |
| `/login` `/register` | 登录 / 注册 | 正则校验、密码显隐、注册后自动登录、带 `redirect` 回跳 |
| `/admin` | 调度后台 | 仅调度管理员：统计卡片、订单调度（筛选/分页/推进状态/详情/删除）、客户留言管理（搜索/标记处理/删除） |
| `*` | 404 | 兜底页 |

## 接口（20 个）

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| GET | `/api/health` | 公开 | 返回 `service=pettrust-api`、`engine=Spring Boot 3.3.5`、`database=MySQL` |
| GET | `/api/bootstrap?limit=` | 公开 | 首屏数据：服务、城市、统计、最新订单（默认 8 条） |
| GET | `/api/services` | 公开 | 6 项服务 |
| GET | `/api/cities` | 公开 | 17 个开通城市 |
| GET | `/api/stats` | 公开 | 运营统计（订单/留言/待处理留言/用户/状态分布/服务分布/总金额） |
| POST | `/api/quote` | 公开 | 服务端报价：`{service,from_city,to_city,weight_index,urgent,tier,days,times,pet_type}` |
| POST | `/api/messages` | 公开 | 提交留言（`name/phone/content`） |
| GET | `/api/orders` | 公开/带 token | `service,keyword,status,mine,page,pageSize`；`mine=true` 需登录；非本人手机号脱敏 |
| GET | `/api/orders/{id}` | 公开/带 token | 订单详情 + `logs` 流转日志；`next_status` 为管理员可推进的前向状态 |
| POST | `/api/orders` | 登录 | 下单（201）；服务端重算价格、强制归属当前账号、按日流水行锁取号 |
| POST | `/api/orders/{id}/cancel` | 登录（本人或 ADMIN） | 仅「已预约」可取消为「已取消」，否则 409 |
| PATCH | `/api/orders/{id}/status` | ADMIN | 推进状态（乐观锁），跳级/非法流转 409 |
| DELETE | `/api/orders/{id}` | 登录（本人或 ADMIN） | 服务中（已接宠/运输中/寄养中/已送达）不可删除（409），否则删除 |
| POST | `/api/auth/register` | 公开 | 注册并自动登录（201），用户名重复 409 |
| POST | `/api/auth/login` | 公开 | 登录返回 `token + user`；同用户名 10 分钟内失败 5 次返回 429 |
| POST | `/api/auth/logout` | 公开 | 销毁当前 token |
| GET | `/api/auth/me` | 登录 | 当前登录用户 |
| GET | `/api/admin/messages` | ADMIN | 留言分页列表（`keyword,page,pageSize`） |
| PATCH | `/api/admin/messages/{id}` | ADMIN | 标记留言「未处理/已处理」（幂等） |
| DELETE | `/api/admin/messages/{id}` | ADMIN | 删除留言（不存在 404） |

统一错误格式：`{"detail":"中文提示","status":状态码}`；`401` 未登录/token 失效，`403` 权限不足，`404` 不存在，`409` 状态冲突/重复，`422` 参数校验失败，`429` 登录限速，`500` 兜底提示。

详见 [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md)。

## 文档

| 文档 | 内容 |
| --- | --- |
| [docs/00-启动与运行指南.md](docs/00-启动与运行指南.md) | 环境要求、一键启动、手动启动、演示账号与演示动线、排错 |
| [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md) | 架构、目录、前端机制、6 张表、状态机、22 个接口、鉴权、报价与校验规则 |
| [docs/02-验收对照-课程评分要求.md](docs/02-验收对照-课程评分要求.md) | 对照两份课程要求文档逐项核验 |
| [docs/03-开发记录-2026-12-18-SpringBoot重构.md](docs/03-开发记录-2026-12-18-SpringBoot重构.md) | 从 FastAPI + SQLite + Vue 2 迁到 Spring Boot + MySQL + Vue 3 的过程与踩坑 |
| [docs/04-期末设计报告.md](docs/04-期末设计报告.md) | 需求分析、系统设计、实现要点、测试、分工 |
| `docs/archive-旧版Vue方案/` | 2026-12-14 之前的旧版 Vue 2 + MySQL「上门托管平台」文档归档，不代表当前代码 |

## 历史版本

- 2026-12-17：Vue 2.7 + jQuery + FastAPI + SQLite 版本（已由本次改造替换，可从 git 历史 `0d14496` 取回）
- 2026-12-18：整体重构为 **Spring Boot 3.3 + MySQL 8 + Vue 3**，补齐账号角色、服务端报价与分页、状态机与流转日志、调度后台、留言处理等完整业务闭环