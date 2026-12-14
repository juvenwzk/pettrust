# 宠信 PetTrust · 后端服务

FastAPI + MySQL 8.0 实现，提供认证、宠物档案、宠托师广场、订单状态机、打卡留证、双向评价六组接口。

## 技术栈

| 层 | 选型 | 说明 |
|---|---|---|
| Web 框架 | FastAPI 0.168 | 依赖注入 + Pydantic 校验，自动生成 OpenAPI |
| ORM | SQLAlchemy 2.1 | 声明式模型，会话按请求注入 |
| 数据库 | MySQL 8.0 / InnoDB / utf8mb4 | 外键与唯一约束由数据库强制 |
| 驱动 | PyMySQL 1.2 | 纯 Python，免编译 |
| 认证 | PyJWT（HS256）+ bcrypt | token 7 天有效；口令哈希与 bcryptjs 格式兼容 |
| 测试 | pytest + httpx（TestClient） | 97 项接口测试，独立测试库 |

## 目录结构

```
server/
├── app/
│   ├── main.py           # 应用入口：异常处理、CORS、日志、静态托管
│   ├── config.py         # 配置（.env / 环境变量）
│   ├── db.py             # 引擎、会话、建库建表
│   ├── models.py         # 6 张表的 ORM 模型
│   ├── schemas.py        # 请求体模型（OpenAPI 结构说明）
│   ├── serializers.py    # ORM -> 响应字典（时间/金额格式化）
│   ├── security.py       # 口令哈希 + JWT
│   ├── response.py       # { code, message, data } 与 ApiError
│   ├── deps.py           # 当前用户 / 角色白名单依赖
│   ├── routers/          # auth / pets / sitters / orders
│   ├── services/         # auth / pet / sitter / order / checkin / review
│   └── seed.py           # 演示数据（幂等）
├── tests/                # pytest：conftest + 5 个测试模块
├── requirements.txt
├── .env.example
└── README.md
```

## 快速开始

完整步骤（含 MySQL 准备、单端口演示、排错）见
[../docs/00-启动与运行指南.md](../docs/00-启动与运行指南.md)。最短路径：

```bash
cd server
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env            # 填 MYSQL_PASSWORD
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 3000
```

- 接口文档：<http://localhost:3000/docs>
- 健康检查：`GET /api/health`

## 配置项（`.env`）

| 变量 | 默认值 | 说明 |
|---|---|---|
| `PORT` | 3000 | 端口（uvicorn 命令行参数优先） |
| `MYSQL_HOST` / `MYSQL_PORT` | 127.0.0.1 / 3306 | 数据库地址 |
| `MYSQL_USER` / `MYSQL_PASSWORD` | root / - | 账号口令 |
| `MYSQL_DATABASE` | pettrust | 库名（启动时自动创建） |
| `JWT_SECRET` | 开发默认值 | **生产必须替换** |
| `JWT_EXPIRES_DAYS` | 7 | token 有效期 |
| `CORS_ORIGINS` | `*` | 允许来源，逗号分隔 |

## 测试

```bash
cd server
.\.venv\Scripts\python.exe -m pytest tests -q          # 97 项
```

测试使用独立库 `pettrust_test`（可用 `MYSQL_TEST_DATABASE` 覆盖），每个用例前清空业务表，
不会影响演示库数据。

## 接口一览

| 方法 | 路径 | 鉴权 | 说明 |
|---|---|---|---|
| POST | `/api/auth/register` | - | 注册（owner / sitter） |
| POST | `/api/auth/login` | - | 登录，返回 token |
| GET | `/api/auth/me` | 登录 | 当前用户 |
| GET/POST | `/api/pets` | owner | 我的宠物列表 / 新建 |
| PUT/DELETE | `/api/pets/{id}` | owner | 更新 / 删除（归属校验） |
| GET | `/api/sitters` | - | 公开列表（关键词 + 分页 + 评分聚合） |
| GET | `/api/sitters/{id}` | - | 公开详情 |
| PUT | `/api/sitters/profile` | sitter | 更新接单档案 |
| POST | `/api/orders` | owner | 下单（时段冲突校验 + 协议快照） |
| GET | `/api/orders` | 登录 | 订单列表（按角色过滤） |
| GET | `/api/orders/{id}` | 双方 | 详情（协议快照 + 状态时间线） |
| POST | `/api/orders/{id}/accept` | sitter | 接单 |
| POST | `/api/orders/{id}/cancel` | 双方 | 取消（2 小时规则 / 爽约记 defaulted） |
| POST | `/api/orders/{id}/checkin` | sitter | 打卡（照片 + 清单，转 servicing） |
| GET | `/api/orders/{id}/checkin` | 双方 | 查看打卡凭证 |
| POST | `/api/orders/{id}/finish` | sitter | 完结（无打卡不可完结） |
| POST | `/api/orders/{id}/review` | 双方 | 互评（完成前彼此不可见） |
| GET | `/api/orders/{id}/review` | 双方 | 查看评价状态 |

统一响应：`{ "code": 0, "message": "ok", "data": ... }`，
错误码 4001 参数 / 4002 未登录 / 4003 无权限 / 4004 不存在 / 4005 状态冲突 / 5000 服务端错误。

## 与前端的关系

前端 `client` 通过 axios（`baseURL: /api`）调用；开发期由 vite 代理到 `:3000`，
演示期由本服务直接托管 `client/dist`，单端口即可完整运行。
