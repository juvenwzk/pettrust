"""`/api/sitters` 路由：公开列表/详情 + 本人档案更新。"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import require_role
from ..response import ApiError, ok
from ..schemas import SitterProfileIn
from ..services import sitter as sitter_service

router = APIRouter(prefix="/api/sitters", tags=["宠托师"])


def _as_dict(payload) -> dict:
    return payload.model_dump() if payload is not None else {}


# 档案编辑：需要登录 + sitter 角色（具体路径先于动态参数注册，防 /{id} 吞路由）
@router.put("/profile", summary="更新本人接单档案")
def update_profile(
    payload: SitterProfileIn | None = None,
    user: dict = Depends(require_role("sitter")),
    db: Session = Depends(get_db),
):
    body = _as_dict(payload)
    invalid = sitter_service.validate_profile_input(body)
    if invalid:
        raise ApiError(4001, invalid)
    return ok(sitter_service.update_profile(db, user["id"], body), "档案已更新")


# 公开接口：列表与详情（获客入口，故意不挂登录依赖）
@router.get("", summary="宠托师公开列表")
def list_sitters(
    q: str = Query(default="", description="关键词（昵称/简介/区域）"),
    page: int = Query(default=1),
    pageSize: int = Query(default=6),
    db: Session = Depends(get_db),
):
    return ok(sitter_service.list_public(db, q=q, page=page, page_size=pageSize))


@router.get("/{sitter_id}", summary="宠托师公开详情")
def get_sitter(sitter_id: int, db: Session = Depends(get_db)):
    row = sitter_service.get_public_by_id(db, sitter_id)
    if row is None:
        raise ApiError(4004, "宠托师不存在")
    return ok(row)
