# 宠信 PetTrust · 宠物托运官网

> 课程项目《Web 开发技术项目设计》(J1602092) —— 宠物专车托运 / 家庭寄养 / 上门喂养 / 健康档案 / 门到门接送 / 托付保障

**Vue 2.7 + Vue Router 3 + jQuery 3 + FastAPI + SQLite**，无构建步骤，双击 `一键启动.bat` 即跑，不依赖 Node、MySQL、npm。
视觉参考 [chongbida.com](https://www.chongbida.com/)：深色导航 + 橙色主色 + 全宽轮播 + 六宫格服务卡 + 最新订单表 + 多栏页脚。

## 一键启动

双击根目录 `一键启动.bat`：自动找 Python → 缺依赖则安装 → 起 FastAPI → 轮询健康检查 → 打开浏览器。
（`一键启动.bat` 只做一件事：用 PowerShell 调 `scripts/start.ps1`；真正的启动逻辑都在 `start.ps1` 里，bat 本身是纯 ASCII，怎么下载都不会因编码或换行符损坏。）

- 页面：<http://127.0.0.1:8000/>　接口文档：<http://127.0.0.1:8000/docs>
- 停止：关闭标题为「宠信 PetTrust 官网后端」的窗口
- 端口 8000 被占用会自动换 8001~8005；已有本服务在跑则直接复用
- 演示账号：`kangcode` / `pt123456`（也可在 `/register` 自助注册）

手动方式：

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8000
```

## 项目结构

```
pettrust/
├─ 一键启动.bat          # 启动入口（纯 ASCII 包装器，转调 scripts/start.ps1）
├─ .gitattributes        # 强制 *.bat / *.cmd / *.ps1 以 CRLF 检出
├─ index.html            # 应用外壳：<pt-header> + <router-view> + <pt-footer>
├─ static/
│  ├─ css/main.css       # 布局骨架与响应式
│  ├─ css/brutal.css     # 新粗野主义设计层（厚描边 / 硬投影 / 方格纸 / 高饱和块面）
│  └─ js/
│     ├─ data.js         # 图标、服务项目、城市里程、状态机、演示订单
│     ├─ china_map.js    # 中国地图底图路径数据（scripts/gen_china_map.py 生成）
│     ├─ util.js         # 金额/里程/脱敏/校验正则/接口数据映射
│     ├─ api.js          # jQuery.ajax 封装：请求、token、401 处理
│     ├─ components.js   # 顶栏/页脚/页头/服务卡/状态徽章/计数器/订单行/报价面板
│     ├─ views/          # 10 个路由视图组件
│     ├─ router.js       # 路由表（11 条 + 404）与标题切换
│     └─ app.js          # 全局总线、登录态、共享状态、v-reveal、启动引导
├─ backend/
│  ├─ app.py             # FastAPI：18 个接口、Pydantic 校验、CORS、/static 托管
│  ├─ db.py              # sqlite3：订单/留言/用户/会话四张表
│  ├─ pricing.py         # 报价规则（服务端为准，前端有同公式兜底）
│  ├─ seed_data.py       # 城市里程、服务项目、状态机、12 条演示订单
│  └─ petturst.db        # 运行时生成，删除即重置
├─ scripts/
│  ├─ start.ps1          # 一键启动逻辑：找 Python、装依赖、选端口、起 uvicorn、等健康检查、开浏览器
│  └─ gen_china_map.py   # 生成首页地图底图（中国 DataV + 周边国家 Natural Earth → 投影/裁剪/简化 → static/js/china_map.js）
└─ docs/                 # 启动指南 / 技术方案 / 验收对照 / 开发记录 / 期末设计报告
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

- 状态机：已预约 → 已接宠 →（运输中 | 寄养中）→ 已送达 → 已完成，跳级返回 `409`
- 删除需 `Authorization: Bearer <token>`，且订单 `phone` 与账号手机号一致，否则 `403`
- 账号密码以「随机盐 + SHA-256」存 SQLite，登录返回 32 位 token

详见 [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md)。

## 文档与验收

| 文档 | 内容 |
| --- | --- |
| [docs/00-启动与运行指南.md](docs/00-启动与运行指南.md) | 启动、演示动线、排错 |
| [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md) | 架构、数据表、接口、报价与校验规则 |
| [docs/02-验收对照-课程评分要求.md](docs/02-验收对照-课程评分要求.md) | **对照两份课程要求文档逐项核验** |
| [docs/03-开发记录-2026-12-17-重构.md](docs/03-开发记录-2026-12-17-重构.md) | 重构过程与踩坑记录 |
| [docs/04-期末设计报告.md](docs/04-期末设计报告.md) | 需求分析、系统设计、实现要点、测试、分工 |

## 旧版说明

2026-12-17 之前是 Vue 2 + Vite + FastAPI + MySQL 的「上门托管平台」版本（15 路由 / 12 组件 / 6 张表），
源码已在重构中移除，文档归档在 `docs/archive-旧版Vue方案/`，代码可从历史 commit `91823b3` 取回：
`git checkout 91823b3 -- client server`
