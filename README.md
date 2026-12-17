# 宠信 PetTrust · 宠物托运官网

> 课程项目《Web 开发技术项目设计》(J1602092) —— 宠物专车托运 / 家庭寄养 / 上门喂养 / 健康档案 / 门到门接送 / 托付保障

单文件前端 + Python 后端，**双击 `一键启动.bat` 即跑**，不依赖 MySQL 与 Node 环境。
视觉参考 [chongbida.com](https://www.chongbida.com/)：深色导航 + 橙色主色 + 全宽轮播 + 六宫格服务卡 + 最新订单 + 多栏页脚。

## 一键启动

双击根目录 `一键启动.bat`：自动找 Python → 缺依赖则安装 → 起 FastAPI → 轮询健康检查 → 打开浏览器。

- 页面：<http://127.0.0.1:8000/>　接口文档：<http://127.0.0.1:8000/docs>
- 停止：关闭标题为「宠信 PetTrust 官网后端」的窗口
- 端口 8000 被占用会自动换 8001~8005；已有本服务在跑则直接复用

手动方式：

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload --port 8000
```

## 项目结构

```
pettrust/
├─ 一键启动.bat        # 起后端 + 开浏览器
├─ index.html          # 前端：8 个 hash 视图，内联 CSS/JS，数据全部走接口
├─ backend/
│  ├─ app.py           # FastAPI：11 个接口、参数校验、CORS、静态托管
│  ├─ db.py            # sqlite3：建表、种子、订单/留言读写
│  ├─ pricing.py       # 报价规则（与前端同公式，服务端为准）
│  ├─ seed_data.py     # 城市里程、服务项目、订单状态机、12 条演示订单
│  └─ petturst.db      # 运行时生成，删除即重置
└─ docs/               # 启动指南 / 技术方案与接口 / 验收对照 / 开发记录
```

## 功能

| 视图 | 内容 |
| --- | --- |
| 首页 | 全宽轮播、四项查询条、六宫格服务卡、最新订单、7×24 联系条 |
| 关于 / 服务 / 联系我们 | 团队、6 项服务详情（锚点跳转）、留言表单 |
| 价格查询 | 选服务/城市/体重/天数即时出价，明细来自 `POST /api/quote` |
| 立即预约 | 8 字段表单 + 正则校验，提交落库生成 `PT...` 单号 |
| 托付记录 / 记录详情 | 按服务与关键词筛选、5 个交接节点时间线 |

## 接口

`GET /api/health`、`/api/bootstrap`、`/api/services`、`/api/cities`、`/api/orders`、`/api/orders/{id}`、`/api/stats`
`POST /api/quote`、`/api/orders`、`/api/messages`
`PATCH /api/orders/{id}/status`（状态机：已预约 → 已接宠 →（运输中 | 寄养中）→ 已送达 → 已完成，跳级返回 409）

详见 [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md)。

## 文档与验收

| 文档 | 内容 |
| --- | --- |
| [docs/00-启动与运行指南.md](docs/00-启动与运行指南.md) | 启动、演示动线、排错 |
| [docs/01-技术方案与接口.md](docs/01-技术方案与接口.md) | 架构、数据表、接口、报价与校验规则 |
| [docs/02-验收对照-课程评分要求.md](docs/02-验收对照-课程评分要求.md) | **对照两份课程要求文档逐项核验 + 缺口整改清单** |
| [docs/03-开发记录-2026-12-17-重构.md](docs/03-开发记录-2026-12-17-重构.md) | 重构过程与踩坑记录 |

## 已知缺口（自查结论）

课程要求「必须使用 Vue.js 或当前流行的前端框架」，并明确 jQuery + Vue 组件/路由（评分标准课程目标 2，占 40 分）。
当前版本是原生 JS 实现，这一条**尚未满足**，逐项差距与整改方案见 `docs/02-验收对照-课程评分要求.md` 第五节。

## 旧版说明

2026-12-17 之前是 Vue 2 + FastAPI + MySQL 的「上门托管平台」版本，源码已在本次重构中移除，
文档归档在 `docs/archive-旧版Vue方案/`，代码可从历史 commit `91823b3` 取回：`git checkout 91823b3 -- client server`。
