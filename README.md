# 宠信 PetTrust

> 让每一次上门喂养，都有据可查、有约可依、有险可保。
>
> 带信任基础设施的宠物上门托管平台（课程项目：《Web开发技术项目设计》J1602092）

## 项目简介

每逢节假日，75% 的养宠家庭有宠物托管需求（细分市场规模约 28 亿元，年增 25%~30%），
但供给端长期处于"三无"状态：无标准、无保险、无监管——交易靠闲鱼和微信，
猫坠楼无人赔、被抓伤没保险、责任无法界定的纠纷被央视等媒体反复报道。

宠信 PetTrust 用一组信任基础设施解决它：

- **实名档案**：宠托师实名 + 养宠经验/资质档案，双向选择有依据
- **电子协议**：下单即签署电子服务协议，协议全文**快照固化**到订单，历史订单不随模板变更
- **打卡留证**：上门强制打卡：时间戳 + 现场照片 + 服务清单逐项勾选，凭证双方可见
- **双向评价**：订单完成互评，互评完成前彼此不可见（防报复性差评），信用沉淀淘汰不专业者
- **责任保险**：二期规划（已在市场分析中论证，本项目范围外）

采用**单边切入**策略：先做宠托师工作台（接单、宠物档案、打卡留证、收款记账），
服务好已在闲鱼/微信手工接单的存量宠托师；宠主预约端同步交付最小闭环，
形成双端可演示系统。

## 技术栈

| 层 | 技术 | 说明 |
|---|---|---|
| 前端 | Vue 2.7 + Vue Router 3 + jQuery 4 | 课程要求：jQuery + Vue 组件化、路由 |
| 构建 | Vite + @vitejs/plugin-vue2 | Vue CLI 进维护模式后的技术决策（见 devlog） |
| 后端 | FastAPI (Python 3.13) | RESTful API，Pydantic 校验 + 统一响应格式与错误码 |
| 数据 | MySQL 8.0 (InnoDB / utf8mb4) | 关系型数据库，外键与唯一约束由数据库强制；SQLAlchemy ORM |
| 留痕 | Git + Conventional Commits + docs/devlog | 全程开发过程可追溯 |

## 文档索引

- [docs/00-启动与运行指南.md](docs/00-启动与运行指南.md) —— **如何启动项目**：环境、MySQL、后端、前端、演示、排错
- [docs/01-市场需求与竞品分析.md](docs/01-市场需求与竞品分析.md) —— 四轮调研证据 + 商业模式
- [docs/02-产品需求说明书.md](docs/02-产品需求说明书.md) —— 13 条用户故事 + 订单状态机
- [docs/03-技术方案设计.md](docs/03-技术方案设计.md) —— 架构/6表结构/API清单/组件清单
- [docs/04-开发计划与里程碑.md](docs/04-开发计划与里程碑.md) —— M0~M5 与验收自查表
- [docs/05-验收自查报告.md](docs/05-验收自查报告.md) —— 对照评分标准逐项核验
- [docs/07-风格借鉴-易领宠.md](docs/07-风格借鉴-易领宠.md) —— 视觉规范：两轮参考站拆解（版式 + 暖色体系）
- [docs/devlog/](docs/devlog/) —— 开发日志（含 AI 协作记录，随源码提交）

## 快速开始

前置：Python 3.11~3.13、Node.js 16+、MySQL 8.0 已启动。

```powershell
# 1) 后端（终端 A）
cd server
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env            # 填 MYSQL_PASSWORD
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 3000

# 2) 前端（终端 B）
cd client
npm install
npm run dev                       # http://localhost:8080
```

> **完整步骤、单端口演示、演示账号、验收流程与排错，全部见
> [docs/00-启动与运行指南.md](docs/00-启动与运行指南.md)。**

## 项目结构

```
pettrust/
├── README.md
├── docs/                  # 全套项目文档（评分标准要求：文档齐全）
│   ├── 00-启动与运行指南.md   # 如何启动项目（环境/MySQL/后端/前端/演示/排错）
│   ├── 01-市场需求与竞品分析.md
│   ├── 02-产品需求说明书.md
│   ├── 03-技术方案设计.md
│   ├── 04-开发计划与里程碑.md
│   ├── 05-验收自查报告.md
│   ├── 07-风格借鉴-易领宠.md  # 视觉规范：两轮参考站拆解
│   └── devlog/            # 开发日志（每日 + AI 协作留痕，随源码提交）
├── client/                # Vue 2 前端（Vite + Vue Router 3 + jQuery）
│   └── src/
│       ├── components/    # 复用组件（PetCard/SitterCard/OrderCard/TrustPanel 等）
│       ├── views/         # 页面（公开页 + owner/sitter 角色页）
│       ├── router/        # 15 条路由 + 角色守卫
│       └── api/           # axios 封装（token/解包/401 清理）
└── server/                # FastAPI + MySQL 后端
    ├── app/
    │   ├── main.py        # 入口：异常处理/CORS/日志/前端静态托管
    │   ├── models.py      # 6 张表的 ORM 模型
    │   ├── routers/       # 路由层：auth/pets/sitters/orders
    │   ├── services/      # 业务层：认证/宠物/宠托师/订单/打卡/评价
    │   └── seed.py        # 幂等演示数据
    ├── tests/             # pytest 接口测试（97 项）
    ├── requirements.txt
    └── README.md          # 后端说明与接口一览
```

## 测试

```bash
# 后端接口测试（独立测试库 pettrust_test，不污染演示数据）
cd server
.\.venv\Scripts\python.exe -m pytest tests -q
# 97 项：认证 14 / 宠物 16 / 宠托师 18 / 订单 23 / 打卡评价 26
```

全部通过 = **97/97**。

## 评分标准映射

| 课程目标 | 本项目对应 |
|---|---|
| 目标1（40%）HTML/CSS/JS 规范 | 组件化页面、统一设计规范（CSS 变量色板 + 1180 栅格 + 28px 暖色卡片体系，见 `docs/07`）、原生 JS + jQuery 交互（表单校验、照片预览、防抖搜索、动画） |
| 目标2（40%）jQuery + Vue 组件/路由 | Vue Router 15 条路由 + 角色守卫，12+ 可复用组件，jQuery 负责 DOM 增强（校验/预览/防抖/动画） |
| 目标3（20%）分析/文档/创新/运行 | 完整 docs 体系（分析/PRD/方案/计划/自查）、订单状态机 + 协议快照 + 打卡留证 + 互评遮蔽机制、devlog 开发留痕、97 项测试全通过、可正常运行 |

## 开发痕迹说明（重要）

开发过程随源码一同交付：

- **docs/devlog/**：8 篇开发日志，逐日记录技术决策、过程问题、AI 协作与修复过程
- **测试用例**：97 项 pytest 覆盖认证/宠物/宠托师/订单状态机/打卡评价，可复现验证
- **docs/05-验收自查报告**：对照评分标准逐项核验，附可复现命令
- **docs/03 §5**：分支策略与 Conventional Commits 规范（提交粒度即任务粒度）

> 交付包为纯净源码（不含 `node_modules`、`.venv`、`.env` 与 `.git`）；
> 首次运行请按 [docs/00-启动与运行指南.md](docs/00-启动与运行指南.md) 安装依赖。


