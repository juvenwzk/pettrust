"""ORM 实体 -> 接口响应字典。

关键约定（与前端 / 原接口保持一致）：
- 所有时间字段输出 "YYYY-MM-DD HH:MM:SS" 字符串，前端直接展示或 slice(0,10)
- 金额（DECIMAL）输出 float，避免 JSON 里出现字符串
- sterilized 输出 0/1，前端按真值判断
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from .models import Checkin, Order, Pet, Review, User


def fmt_dt(value: datetime | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return str(value)


def fmt_date(value: date | datetime | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y-%m-%d")
    return str(value)


def num(value: Any) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, Decimal):
        return float(value)
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def user_public(user: User) -> dict[str, Any]:
    """对外用户对象：剔除 password_hash。"""
    return {
        "id": user.id,
        "role": user.role,
        "nickname": user.nickname,
        "phone": user.phone,
        "real_name": user.real_name,
        "avatar": user.avatar,
        "region": user.region,
        "bio": user.bio,
        "price_base": num(user.price_base),
        "price_per_km": num(user.price_per_km),
        "experience_years": user.experience_years,
        "created_at": fmt_dt(user.created_at),
    }


def sitter_public(user: User, avg_rating: float | None, review_count: int) -> dict[str, Any]:
    """公开宠托师档案：不含手机号等隐私字段。"""
    return {
        "id": user.id,
        "nickname": user.nickname,
        "avatar": user.avatar,
        "region": user.region,
        "bio": user.bio,
        "price_base": num(user.price_base),
        "price_per_km": num(user.price_per_km),
        "experience_years": user.experience_years,
        "created_at": fmt_dt(user.created_at),
        "avg_rating": avg_rating,
        "review_count": review_count,
    }


def pet_public(pet: Pet) -> dict[str, Any]:
    return {
        "id": pet.id,
        "owner_id": pet.owner_id,
        "name": pet.name,
        "species": pet.species,
        "breed": pet.breed,
        "age": pet.age,
        "gender": pet.gender,
        "sterilized": int(pet.sterilized or 0),
        "health_notes": pet.health_notes,
        "feeding_taboo": pet.feeding_taboo,
        "photo": pet.photo,
        "created_at": fmt_dt(pet.created_at),
    }


def order_summary(
    order: Order, pet_name: str, pet_species: str, sitter_nickname: str
) -> dict[str, Any]:
    return {
        "id": order.id,
        "code": order.code,
        "status": order.status,
        "price": num(order.price),
        "service_date": fmt_date(order.service_date),
        "time_slot": order.time_slot,
        "pet_id": order.pet_id,
        "pet_name": pet_name,
        "pet_species": pet_species,
        "sitter_id": order.sitter_id,
        "sitter_nickname": sitter_nickname,
        "owner_id": order.owner_id,
        "created_at": fmt_dt(order.created_at),
    }


def checkin_public(checkin: Checkin, sitter_nickname: str, tasks_label: list[str]) -> dict[str, Any]:
    return {
        "id": checkin.id,
        "order_id": checkin.order_id,
        "sitter_id": checkin.sitter_id,
        "photos": checkin.photos or [],
        "tasks_checked": checkin.tasks_checked or [],
        "tasks_label": tasks_label,
        "note": checkin.note,
        "location_text": checkin.location_text,
        "created_at": fmt_dt(checkin.created_at),
        "sitter_nickname": sitter_nickname,
    }


def review_public(review: Review) -> dict[str, Any]:
    return {
        "id": review.id,
        "order_id": review.order_id,
        "reviewer_id": review.reviewer_id,
        "reviewer_role": review.reviewer_role,
        "reviewee_id": review.reviewee_id,
        "rating": review.rating,
        "content": review.content,
        "created_at": fmt_dt(review.created_at),
    }
