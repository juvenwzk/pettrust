"""双向评价业务层——互评完成前彼此不可见（防报复性差评）。

- 仅 pending_review / completed 状态可评价；一单每人限评一次（唯一约束）
- 双方互评完成后：pending_review -> completed 自动流转
- 我的评价提交后、对方未提交前，查看只能看到「已评价/待评价」状态，不显示内容与星级
"""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Order, Review, User
from ..response import ApiError
from . import order as order_service


def validate_review_input(body: dict[str, Any]) -> str | None:
    rating = body.get("rating")
    content = body.get("content")
    try:
        n = float(rating)
    except (TypeError, ValueError):
        return "评分需为 1-5 的整数"
    if n != int(n) or n < 1 or n > 5:
        return "评分需为 1-5 的整数"
    if content and len(str(content)) > 500:
        return "评价内容不能超过 500 字"
    return None


def submit(db: Session, order_id: int, user_id: int, role: str, body: dict[str, Any]) -> dict:
    order = db.get(Order, order_id)
    if order is None:
        raise ApiError(4004, "订单不存在")
    if user_id not in (order.owner_id, order.sitter_id):
        raise ApiError(4003, "无权评价该订单")
    if role not in ("owner", "sitter"):
        raise ApiError(4003, "仅宠主与宠托师可互评")
    if order.status not in ("pending_review", "completed"):
        raise ApiError(4005, f"订单当前状态 {order.status} 不允许评价（须先完结服务）")

    dup = db.execute(
        select(Review.id).where(Review.order_id == order_id, Review.reviewer_id == user_id)
    ).scalar_one_or_none()
    if dup:
        raise ApiError(4005, "您已评价过该订单")

    invalid = validate_review_input(body)
    if invalid:
        raise ApiError(4001, invalid)

    reviewee_id = order.sitter_id if role == "owner" else order.owner_id
    content = str(body.get("content") or "").strip() or None
    db.add(
        Review(
            order_id=order_id,
            reviewer_id=user_id,
            reviewer_role=role,
            reviewee_id=reviewee_id,
            rating=int(float(body["rating"])),
            content=content,
        )
    )
    db.flush()

    moved = None
    if order.status == "pending_review":
        count = db.execute(
            select(func.count(Review.id)).where(Review.order_id == order_id)
        ).scalar_one()
        if count >= 2:
            moved = order_service.transition(
                db, order_id, user_id, role, "completed", "双方互评完成，订单结束"
            )
    db.commit()
    return {"review": view_for(db, order_id, user_id), "order": moved}


def view_for(db: Session, order_id: int, viewer_id: int) -> dict:
    """评价视图：互评完成前不展示对方内容（防报复性差评）。"""
    rows = db.execute(
        select(Review, User.nickname)
        .join(User, User.id == Review.reviewer_id)
        .where(Review.order_id == order_id)
        .order_by(Review.id.asc())
    ).all()
    mine = next((r for r, _ in rows if r.reviewer_id == viewer_id), None)
    other = next((r for r, _ in rows if r.reviewer_id != viewer_id), None)

    if other is None:
        other_view = {"revealed": False, "rating": None, "content": None}
    elif mine is not None:
        other_view = {
            "revealed": True,
            "rating": other.rating,
            "content": other.content,
            "created_at": other.created_at.strftime("%Y-%m-%d %H:%M:%S") if other.created_at else None,
        }
    else:
        other_view = {"revealed": False, "rating": None, "content": None, "created_at": None}

    return {
        "my_review": (
            {
                "rating": mine.rating,
                "content": mine.content,
                "created_at": mine.created_at.strftime("%Y-%m-%d %H:%M:%S") if mine.created_at else None,
            }
            if mine
            else None
        ),
        "other_review": other_view,
        "both_submitted": len(rows) >= 2,
    }


def can_view(db: Session, order_id: int, user_id: int, role: str) -> dict:
    order = db.get(Order, order_id)
    if order is None:
        return {"allowed": False, "code": 4004, "error": "订单不存在"}
    if role != "admin" and user_id not in (order.owner_id, order.sitter_id):
        return {"allowed": False, "code": 4003, "error": "无权查看该订单评价"}
    return {"allowed": True}
