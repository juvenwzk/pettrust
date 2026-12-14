"""宠托师业务层。

- 公开列表/详情：无需登录（获客入口），只输出 sitter 角色
- 档案更新：sitter 本人编辑自己的接单资料
- 评分聚合：reviews 表 AVG(rating)+COUNT 点亮 avg_rating / review_count
"""

from typing import Any

from sqlalchemy import and_, case, func, select
from sqlalchemy.orm import Session

from ..models import Review, User
from ..response import ApiError
from ..serializers import sitter_public


def validate_profile_input(body: dict[str, Any]) -> str | None:
    region = body.get("region")
    bio = body.get("bio")
    avatar = body.get("avatar")

    if region and len(str(region)) > 50:
        return "所在区域不能超过 50 字"
    if bio and len(str(bio)) > 300:
        return "个人简介不能超过 300 字"

    def check_num(value: Any, label: str, low: float, high: float) -> str | None:
        if value is None or value == "":
            return None
        try:
            n = float(value)
        except (TypeError, ValueError):
            return f"{label}需在 {low}-{high} 之间"
        if n < low or n > high:
            return f"{label}需在 {low}-{high} 之间"
        return None

    if avatar and not str(avatar).startswith(("http://", "https://")):
        return "头像链接需以 http(s):// 开头"
    return (
        check_num(body.get("price_base"), "基础报价", 0, 9999)
        or check_num(body.get("price_per_km"), "每公里加价", 0, 999)
        or check_num(body.get("experience_years"), "接单经验（年）", 0, 50)
    )


def aggregate_for_sitter(db: Session, sitter_id: int) -> tuple[float | None, int]:
    """聚合评分：ROUND(AVG(rating),1) + COUNT(*)。"""
    row = db.execute(
        select(func.round(func.avg(Review.rating), 1), func.count(Review.id)).where(
            Review.reviewee_id == sitter_id
        )
    ).one()
    avg, count = row[0], row[1]
    return (None if avg is None else float(avg), int(count or 0))


def _with_rating(db: Session, user: User) -> dict:
    avg, count = aggregate_for_sitter(db, user.id)
    return sitter_public(user, avg, count)


def list_public(
    db: Session, *, q: str = "", page: Any = 1, page_size: Any = 6
) -> dict:
    try:
        size = min(max(int(page_size or 6), 1), 20)
    except (TypeError, ValueError):
        size = 6
    try:
        current = max(int(page or 1), 1)
    except (TypeError, ValueError):
        current = 1

    like = f"%{str(q).strip()}%"
    where = and_(
        User.role == "sitter",
        (User.nickname.like(like)) | (User.bio.like(like)) | (User.region.like(like)),
    )

    total = db.execute(select(func.count(User.id)).where(where)).scalar_one()
    rows = db.execute(
        select(User)
        .where(where)
        # 有接单资料（region 或 bio 非空）的排前面，避免空档案刷屏
        .order_by(
            case((and_(User.region.is_(None), User.bio.is_(None)), 1), else_=0),
            User.experience_years.desc(),
            User.id.asc(),
        )
        .limit(size)
        .offset((current - 1) * size)
    ).scalars().all()

    return {
        "list": [_with_rating(db, u) for u in rows],
        "pagination": {
            "page": current,
            "pageSize": size,
            "total": total,
            "totalPages": -(-total // size) or 1,
        },
    }


def get_public_by_id(db: Session, sitter_id: int) -> dict | None:
    user = db.execute(
        select(User).where(User.id == sitter_id, User.role == "sitter")
    ).scalar_one_or_none()
    return _with_rating(db, user) if user else None


def update_profile(db: Session, user_id: int, body: dict[str, Any]) -> dict:
    user = db.execute(
        select(User).where(User.id == user_id, User.role == "sitter")
    ).scalar_one_or_none()
    if user is None:
        raise ApiError(4004, "宠托师账号不存在")

    def optional_num(key: str) -> float | None:
        value = body.get(key)
        return None if value is None or value == "" else float(value)

    user.region = body.get("region") or None
    user.bio = body.get("bio") or None
    user.price_base = optional_num("price_base")
    user.price_per_km = optional_num("price_per_km")
    years = optional_num("experience_years")
    user.experience_years = None if years is None else int(years)
    user.avatar = body.get("avatar") or None
    db.commit()
    db.refresh(user)
    return get_public_by_id(db, user.id)
