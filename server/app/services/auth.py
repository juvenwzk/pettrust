"""认证业务层：注册 / 登录 / 当前用户。"""

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import User
from ..response import ApiError
from ..security import hash_password, verify_password
from ..serializers import user_public

PHONE_RE = re.compile(r"^1[3-9]\d{9}$")


def validate_register_input(
    role: str | None, nickname: str | None, phone: str | None, password: str | None
) -> str | None:
    if role not in ("owner", "sitter"):
        return "角色参数不合法（仅允许 owner / sitter）"
    if not nickname or len(str(nickname).strip()) < 2:
        return "昵称至少 2 个字符"
    if not phone or not PHONE_RE.match(str(phone)):
        return "手机号格式不正确"
    if not password or len(str(password)) < 6:
        return "密码至少 6 位"
    return None


def register(
    db: Session, *, role: str, nickname: str, phone: str, password: str
) -> dict:
    exists = db.execute(select(User.id).where(User.phone == phone)).scalar_one_or_none()
    if exists:
        raise ApiError(4001, "该手机号已注册")

    user = User(
        role=role,
        nickname=str(nickname).strip(),
        phone=str(phone),
        password_hash=hash_password(str(password)),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user_public(user)


def login(db: Session, *, phone: str | None, password: str | None) -> dict:
    row = db.execute(select(User).where(User.phone == phone)).scalar_one_or_none()
    if row is None or not verify_password(str(password), row.password_hash):
        raise ApiError(4001, "手机号或密码错误")
    return user_public(row)


def find_user_by_id(db: Session, user_id: int) -> dict | None:
    row = db.get(User, user_id)
    return user_public(row) if row else None
