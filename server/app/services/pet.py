"""宠物档案业务层。

所有操作强制归属校验：只能读写自己名下的宠物（owner_id = 当前用户）。
species 在 cat/dog 基础上增加 other（兔子/仓鼠等），偏差已记录 devlog。
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Pet
from ..response import ApiError
from ..serializers import pet_public

SPECIES = ["cat", "dog", "other"]
GENDERS = ["male", "female", "unknown"]
SPECIES_LABEL = {"cat": "猫", "dog": "狗", "other": "其他"}


def validate_pet_input(body: dict[str, Any]) -> str | None:
    name = body.get("name")
    species = body.get("species")
    breed = body.get("breed")
    age = body.get("age")
    gender = body.get("gender")
    sterilized = body.get("sterilized")

    if not name or len(str(name).strip()) == 0:
        return "宠物名字不能为空"
    if len(str(name).strip()) > 20:
        return "宠物名字不能超过 20 字"
    if species not in SPECIES:
        return "物种参数不合法（cat / dog / other）"
    if breed and len(str(breed)) > 30:
        return "品种不能超过 30 字"
    if age is not None and age != "":
        try:
            n = float(age)
        except (TypeError, ValueError):
            return "年龄需为 0-40 的整数（岁）"
        if n != int(n) or n < 0 or n > 40:
            return "年龄需为 0-40 的整数（岁）"
    if gender and gender not in GENDERS:
        return "性别参数不合法"
    if sterilized is not None and sterilized not in (0, 1, True, False):
        return "绝育标记不合法"
    if body.get("health_notes") and len(str(body["health_notes"])) > 500:
        return "健康备注不能超过 500 字"
    if body.get("feeding_taboo") and len(str(body["feeding_taboo"])) > 500:
        return "喂养禁忌不能超过 500 字"
    return None


def _normalize(body: dict[str, Any]) -> dict[str, Any]:
    age = body.get("age")
    return {
        "name": str(body.get("name")).strip(),
        "species": body.get("species"),
        "breed": str(body["breed"]).strip() if body.get("breed") else None,
        "age": None if age is None or age == "" else int(float(age)),
        "gender": body.get("gender") or "unknown",
        "sterilized": 1 if body.get("sterilized") else 0,
        "health_notes": body.get("health_notes") or None,
        "feeding_taboo": body.get("feeding_taboo") or None,
        "photo": body.get("photo") or None,
    }


def list_by_owner(db: Session, owner_id: int) -> list[dict]:
    rows = db.execute(
        select(Pet).where(Pet.owner_id == owner_id).order_by(Pet.created_at.desc(), Pet.id.desc())
    ).scalars().all()
    return [pet_public(p) for p in rows]


def find_by_id(db: Session, pet_id: int) -> Pet | None:
    return db.get(Pet, pet_id)


def create(db: Session, owner_id: int, body: dict[str, Any]) -> dict:
    data = _normalize(body)
    pet = Pet(owner_id=owner_id, **data)
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet_public(pet)


def update(db: Session, owner_id: int, pet_id: int, body: dict[str, Any]) -> dict:
    pet = db.get(Pet, pet_id)
    if pet is None:
        raise ApiError(4004, "宠物不存在")
    if pet.owner_id != owner_id:
        raise ApiError(4003, "无权修改他人宠物档案")

    merged = {**pet_public(pet), **body}
    data = _normalize(merged)
    for key, value in data.items():
        setattr(pet, key, value)
    db.commit()
    db.refresh(pet)
    return pet_public(pet)


def remove(db: Session, owner_id: int, pet_id: int) -> dict:
    pet = db.get(Pet, pet_id)
    if pet is None:
        raise ApiError(4004, "宠物不存在")
    if pet.owner_id != owner_id:
        raise ApiError(4003, "无权删除他人宠物档案")

    db.delete(pet)
    try:
        db.commit()
    except IntegrityError:
        # MySQL 外键生效（SQLite 版默认未开启外键）：有订单引用时不允许删除
        db.rollback()
        raise ApiError(4005, "该宠物已有订单记录，不能删除") from None
    return {"deleted": True}
