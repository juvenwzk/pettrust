"""`/api/auth` 路由：注册 / 登录 / 当前用户。"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user
from ..response import ApiError, ok
from ..schemas import LoginIn, RegisterIn
from ..security import create_token
from ..services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["认证"])


def _as_dict(payload) -> dict:
    return payload.model_dump() if payload is not None else {}


@router.post("/register", summary="注册（owner / sitter）")
def register(payload: RegisterIn | None = None, db: Session = Depends(get_db)):
    body = _as_dict(payload)
    invalid = auth_service.validate_register_input(
        body.get("role"), body.get("nickname"), body.get("phone"), body.get("password")
    )
    if invalid:
        raise ApiError(4001, invalid)

    user = auth_service.register(
        db,
        role=body["role"],
        nickname=body["nickname"],
        phone=body["phone"],
        password=body["password"],
    )
    return ok({"token": create_token(user), "user": user}, "注册成功")


@router.post("/login", summary="登录")
def login(payload: LoginIn | None = None, db: Session = Depends(get_db)):
    body = _as_dict(payload)
    phone, password = body.get("phone"), body.get("password")
    if not phone or not password:
        raise ApiError(4001, "请输入手机号与密码")

    user = auth_service.login(db, phone=phone, password=password)
    return ok({"token": create_token(user), "user": user}, "登录成功")


@router.get("/me", summary="当前登录用户信息")
def me(user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    row = auth_service.find_user_by_id(db, user["id"])
    if row is None:
        raise ApiError(4004, "用户不存在")
    return ok(row)
