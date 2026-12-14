"""打卡留证业务层——信任机制的核心凭证。

- 一单一条 checkin（表唯一约束）：照片 + 服务清单勾选 + 时间戳固化
- 打卡触发 accepted -> servicing（仅本单宠托师可打卡）
- 完结服务 servicing -> pending_review，强制「无打卡不可完结」
- 打卡记录订单双方可见，作为争议裁定凭证（协议第四条）
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Checkin, Order, User
from ..response import ApiError
from ..serializers import checkin_public
from . import order as order_service

TASKS = [
    {"key": "feeding", "label": "喂食"},
    {"key": "water", "label": "换水"},
    {"key": "cleaning", "label": "清洁猫砂/犬舍"},
    {"key": "play", "label": "陪玩互动"},
    {"key": "health_check", "label": "健康状况观察"},
]
TASK_LABELS = {t["key"]: t["label"] for t in TASKS}


def validate_checkin_input(body: dict[str, Any]) -> str | None:
    photos = body.get("photos")
    tasks_checked = body.get("tasks_checked")
    note = body.get("note")
    location_text = body.get("location_text")

    if photos is not None and not isinstance(photos, list):
        return "照片列表格式不正确"
    if isinstance(photos, list) and len(photos) > 9:
        return "最多上传 9 张照片"
    if isinstance(photos, list) and any(
        not isinstance(p, str) or len(p) > 500 for p in photos
    ):
        return "照片地址格式不正确"
    if tasks_checked is not None and not isinstance(tasks_checked, list):
        return "服务清单格式不正确"
    if isinstance(tasks_checked, list) and any(t not in TASK_LABELS for t in tasks_checked):
        return "服务清单包含未知项目"
    if note and len(str(note)) > 500:
        return "备注不能超过 500 字"
    if location_text and len(str(location_text)) > 100:
        return "地点说明不能超过 100 字"
    return None


def check_in(db: Session, order_id: int, sitter_id: int, body: dict[str, Any]) -> dict:
    order = db.get(Order, order_id)
    if order is None:
        raise ApiError(4004, "订单不存在")
    if order.sitter_id != sitter_id:
        raise ApiError(4003, "只有本单宠托师可以打卡")
    if order.status != "accepted":
        raise ApiError(4005, f"订单当前状态 {order.status} 不允许打卡（须先接单）")

    existing = db.execute(
        select(Checkin.id).where(Checkin.order_id == order_id)
    ).scalar_one_or_none()
    if existing:
        raise ApiError(4005, "该订单已打卡，不可重复提交")

    invalid = validate_checkin_input(body)
    if invalid:
        raise ApiError(4001, invalid)

    photos = body.get("photos") or []
    tasks = body.get("tasks_checked") or []
    note = str(body.get("note") or "").strip()
    location = str(body.get("location_text") or "").strip()

    checkin = Checkin(
        order_id=order_id,
        sitter_id=sitter_id,
        photos=photos,
        tasks_checked=tasks,
        note=note or None,
        location_text=location or None,
    )
    db.add(checkin)
    # 状态流转与打卡在同一事务内：流转失败则整体回滚，避免留下脏凭证
    db.flush()
    try:
        moved = order_service.transition(
            db,
            order_id,
            sitter_id,
            "sitter",
            "servicing",
            f"上门打卡留证（照片 {len(photos)} 张 / 清单 {len(tasks)} 项）",
        )
    except Exception:
        db.rollback()
        raise

    data = find_by_order(db, order_id, sitter_id, "sitter")
    return {"checkin": data, "order": moved}


def finish(db: Session, order_id: int, sitter_id: int) -> dict:
    order = db.get(Order, order_id)
    if order is None:
        raise ApiError(4004, "订单不存在")
    if order.sitter_id != sitter_id:
        raise ApiError(4003, "只有本单宠托师可以完结服务")
    if order.status != "servicing":
        raise ApiError(4005, f"订单当前状态 {order.status} 不允许完结（须先打卡）")
    exists = db.execute(
        select(Checkin.id).where(Checkin.order_id == order_id)
    ).scalar_one_or_none()
    if not exists:
        raise ApiError(4005, "无打卡记录不可完结服务")
    return order_service.transition(
        db, order_id, sitter_id, "sitter", "pending_review", "服务完成，等待双方互评"
    )


def find_by_order(db: Session, order_id: int, user_id: int, role: str) -> dict | None:
    order = db.get(Order, order_id)
    if order is None:
        return None
    if role != "admin" and user_id not in (order.owner_id, order.sitter_id):
        return {"forbidden": True}

    row = db.execute(
        select(Checkin).where(Checkin.order_id == order_id)
    ).scalar_one_or_none()
    if row is None:
        return None

    sitter = db.get(User, row.sitter_id)
    tasks = row.tasks_checked or []
    return checkin_public(
        row,
        sitter.nickname if sitter else None,
        [TASK_LABELS.get(k, k) for k in tasks],
    )
