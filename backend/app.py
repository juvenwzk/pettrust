"""宠信 PetTrust · Python 后端（FastAPI + SQLite）

启动：
    cd backend
    python -m pip install -r requirements.txt
    python -m uvicorn app:app --reload --port 8000
然后访问 http://127.0.0.1:8000

前端 index.html 由本服务托管；直接双击 index.html 打开时，
前端会自动去找 http://127.0.0.1:8000 的接口（本服务已开 CORS）。
"""

from datetime import date as date_cls, datetime
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import db
import pricing
from seed_data import CITIES, SERVICES, STATUS_FLOW, STATUS_NEXT, TIMELINE_STEPS

ROOT = Path(__file__).resolve().parent.parent

app = FastAPI(title="宠信 PetTrust API", version="1.0.0",
              description="宠物托运 / 寄养 / 上门喂养服务的课程作业后端")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def no_store_frontend(request, call_next):
    """前端外壳与静态资源不走强缓存：改了 JS/CSS 后普通刷新就能生效。"""
    response = await call_next(request)
    path = request.url.path
    if path in ("/", "/index.html") or path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
    return response


db.init_db()


# ----------------------------------------------------------------- 数据模型
class QuoteIn(BaseModel):
    service: str = Field(default="ride", description="ride/foster/feed/escort/health/trust")
    from_city: str = "广州"
    to_city: str = "长沙"
    weight_index: int = Field(default=0, ge=0, le=3)
    urgent: bool = False
    tier: str = "108"
    days: int = Field(default=5, ge=1, le=90)
    times: int = Field(default=6, ge=1, le=60)
    pet_type: str = "dog"


class OrderIn(BaseModel):
    owner: str = Field(min_length=2, max_length=20, description="联系人")
    phone: str = Field(pattern=r"^1[3-9]\d{9}$", description="11 位手机号")
    service: str = Field(description="服务 key：ride/foster/feed/health/escort/trust")
    pet_type: str = "犬"
    breed: str = Field(min_length=1, max_length=30)
    weight: float = Field(gt=0, le=90, description="公斤")
    from_city: str = Field(min_length=1, max_length=20)
    to_city: str = Field(min_length=1, max_length=20)
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="接宠日期 YYYY-MM-DD")
    vaccine: str = ""
    note: str = ""


class StatusIn(BaseModel):
    status: str


class MessageIn(BaseModel):
    name: str = Field(min_length=1, max_length=20)
    phone: str = Field(pattern=r"^1[3-9]\d{9}$")
    content: str = Field(min_length=5, max_length=500)


class RegisterIn(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_]{6,20}$", description="6-20 位字母、数字、下划线")
    nickname: str = Field(min_length=2, max_length=12)
    phone: str = Field(pattern=r"^1[3-9]\d{9}$")
    password: str = Field(pattern=r"^[A-Za-z0-9_.@-]{6,20}$")


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=1, max_length=64)


# ----------------------------------------------------------------- 登录态
def token_of(authorization: Optional[str]) -> str:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return ""


def current_user(authorization: Optional[str] = Header(default=None)) -> dict:
    user = db.user_by_token(token_of(authorization))
    if not user:
        raise HTTPException(status_code=401, detail="登录状态已失效，请重新登录")
    return user


# ----------------------------------------------------------------- 工具
def service_by_key(key: str) -> dict:
    for s in SERVICES:
        if s["key"] == key:
            return s
    raise HTTPException(status_code=422, detail=f"未知的服务类型：{key}")


def estimate_price(service_key: str, data: dict) -> int:
    """下单时按已有信息估算价格，无法估算的服务返回 0（前端显示面议）。"""
    if service_key not in ("ride", "escort"):
        return 0
    result = pricing.quote(
        service=service_key,
        from_city=data["from_city"],
        to_city=data["to_city"],
        weight_index=pricing.weight_index_of(float(data["weight"])),
    )
    return result["total"]


def with_timeline(order: dict) -> dict:
    """把状态翻译成 5 个节点，便于前端画进度条。"""
    status = order["status"]
    if status in ("运输中", "寄养中"):
        current = 2
    elif status == "已送达":
        current = 3
    elif status == "已完成":
        current = 4
    elif status == "已接宠":
        current = 1
    else:
        current = 0

    timeline = []
    for i, step in enumerate(TIMELINE_STEPS):
        state = "done" if i < current else ("now" if i == current else "todo")
        timeline.append({"title": step["title"], "note": step["note"], "state": state})

    order = dict(order)
    order["timeline"] = timeline
    order["price_text"] = pricing.money(order["price"]) if order["price"] else "免费 / 面议"
    order["next_status"] = STATUS_NEXT.get(status, [])
    return order


# ----------------------------------------------------------------- 基础接口
@app.get("/api/health", summary="健康检查")
def health():
    return {"ok": True, "service": "petturst-api", "time": datetime.now().isoformat(timespec="seconds")}


@app.get("/api/bootstrap", summary="首屏数据：服务、城市、统计、最近订单")
def bootstrap(limit: int = Query(default=8, ge=1, le=200)):
    return {
        "services": SERVICES,
        "cities": CITIES,
        "stats": db.order_stats(),
        "orders": [with_timeline(o) for o in db.list_orders(limit=limit)],
        "status_flow": STATUS_FLOW,
        "server_time": datetime.now().isoformat(timespec="seconds"),
    }


@app.get("/api/services", summary="服务项目")
def get_services():
    return {"items": SERVICES}


@app.get("/api/cities", summary="服务城市")
def get_cities():
    return {"items": CITIES}


# ----------------------------------------------------------------- 报价
@app.post("/api/quote", summary="计算参考价")
def post_quote(payload: QuoteIn):
    service_by_key(payload.service)
    return pricing.quote(
        service=payload.service,
        from_city=payload.from_city,
        to_city=payload.to_city,
        weight_index=payload.weight_index,
        urgent=payload.urgent,
        tier=payload.tier,
        days=payload.days,
        times=payload.times,
        pet_type=payload.pet_type,
    )


# ----------------------------------------------------------------- 订单
@app.get("/api/orders", summary="订单列表（可按服务/关键词筛选）")
def get_orders(service: str = "", keyword: str = "", limit: int = Query(default=50, ge=1, le=200)):
    items = [with_timeline(o) for o in db.list_orders(service=service, keyword=keyword, limit=limit)]
    return {"total": len(items), "items": items}


@app.get("/api/orders/{order_id}", summary="订单详情")
def get_order(order_id: str):
    order = db.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    return with_timeline(order)


@app.post("/api/orders", status_code=201, summary="提交预约（生成订单，需登录）")
def post_order(payload: OrderIn, user: dict = Depends(current_user)):  # noqa: B008
    if payload.date < date_cls.today().isoformat():
        raise HTTPException(status_code=422, detail="接宠日期不能早于今天")
    service = service_by_key(payload.service)
    data = payload.model_dump()
    data["service_key"] = payload.service
    data["service_name"] = service["name"]
    # 归属固定取当前登录账号，避免前端随意改联系人/手机号冒名下单
    data["owner"] = user["nickname"] or user["username"]
    data["phone"] = user["phone"] or payload.phone
    data["user_id"] = user["id"]
    data["price"] = estimate_price(payload.service, data)
    order = db.create_order(data)
    return with_timeline(order)


@app.patch("/api/orders/{order_id}/status", summary="推进一步订单状态（调度后台用）")
def patch_status(order_id: str, payload: StatusIn):
    order = db.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    allowed = STATUS_NEXT.get(order["status"], [])
    if payload.status not in allowed:
        raise HTTPException(
            status_code=409,
            detail=f"状态不能从「{order['status']}」直接变成「{payload.status}」，可选：{allowed or '无'}",
        )
    updated = db.update_status(order_id, payload.status)
    return with_timeline(updated)


# ----------------------------------------------------------------- 账号
@app.post("/api/auth/register", status_code=201, summary="注册并自动登录")
def register(payload: RegisterIn):
    if db.get_user_by_username(payload.username):
        raise HTTPException(status_code=409, detail="这个用户名已经被注册了")
    row = db.create_user(payload.username, payload.nickname, payload.phone, payload.password)
    token = db.create_session(row["id"])
    return {"token": token, "user": db.public_user(row)}


@app.post("/api/auth/login", summary="登录，返回 token")
def login(payload: LoginIn):
    row = db.get_user_by_username(payload.username)
    if not row or not db.verify_password(payload.password, row["salt"], row["pwd_hash"]):
        raise HTTPException(status_code=401, detail="用户名或密码不正确")
    token = db.create_session(row["id"])
    return {"token": token, "user": db.public_user(row)}


@app.post("/api/auth/logout", summary="退出登录（销毁 token）")
def logout(authorization: Optional[str] = Header(default=None)):
    db.delete_session(token_of(authorization))
    return {"ok": True}


@app.get("/api/auth/me", summary="当前登录用户")
def me(user: dict = Depends(current_user)):  # noqa: B008 - FastAPI 依赖注入
    return db.public_user(user)


@app.delete("/api/orders/{order_id}", summary="删除订单（需登录，且手机号与订单一致）")
def delete_order(order_id: str, user: dict = Depends(current_user)):  # noqa: B008
    order = db.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    mine = order.get("user_id") == user["id"]
    same_phone = str(order.get("phone", "")) and str(order.get("phone")) == str(user.get("phone", ""))
    if not (mine or same_phone):
        raise HTTPException(status_code=403, detail="只能删除自己名下（手机号一致）的订单")
    db.delete_order(order_id)
    return {"ok": True, "id": order_id, "message": f"订单 {order_id} 已删除"}


# ----------------------------------------------------------------- 留言
@app.post("/api/messages", status_code=201, summary="提交留言")
def post_message(payload: MessageIn):
    msg_id = db.create_message(payload.name, payload.phone, payload.content)
    return {"ok": True, "id": msg_id, "message": "留言已收到，客服会在 2 小时内联系您"}


@app.get("/api/stats", summary="运营统计")
def get_stats():
    return db.order_stats()


# ----------------------------------------------------------------- 静态页面
@app.get("/", include_in_schema=False)
@app.get("/index.html", include_in_schema=False)
def index_page():
    return FileResponse(ROOT / "index.html", media_type="text/html")


if (ROOT / "assets").exists():
    app.mount("/assets", StaticFiles(directory=ROOT / "assets"), name="assets")

if (ROOT / "static").exists():
    app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
