"""`/api/pets` 路由：全部需要登录且仅限 owner 角色。"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import require_role
from ..response import ApiError, ok
from ..schemas import PetIn
from ..services import pet as pet_service

router = APIRouter(
    prefix="/api/pets",
    tags=["宠物档案"],
    dependencies=[Depends(require_role("owner"))],
)


def _as_dict(payload) -> dict:
    return payload.model_dump() if payload is not None else {}


@router.get("", summary="我的宠物列表")
def list_pets(user: dict = Depends(require_role("owner")), db: Session = Depends(get_db)):
    return ok(pet_service.list_by_owner(db, user["id"]))


@router.post("", summary="新建宠物档案")
def create_pet(
    payload: PetIn | None = None,
    user: dict = Depends(require_role("owner")),
    db: Session = Depends(get_db),
):
    body = _as_dict(payload)
    invalid = pet_service.validate_pet_input(body)
    if invalid:
        raise ApiError(4001, invalid)
    return ok(pet_service.create(db, user["id"], body), "宠物档案已创建")


@router.put("/{pet_id}", summary="更新宠物档案")
def update_pet(
    pet_id: int,
    payload: PetIn | None = None,
    user: dict = Depends(require_role("owner")),
    db: Session = Depends(get_db),
):
    body = _as_dict(payload)
    invalid = pet_service.validate_pet_input(body)
    if invalid:
        raise ApiError(4001, invalid)
    return ok(pet_service.update(db, user["id"], pet_id, body), "宠物档案已更新")


@router.delete("/{pet_id}", summary="删除宠物档案")
def delete_pet(
    pet_id: int,
    user: dict = Depends(require_role("owner")),
    db: Session = Depends(get_db),
):
    return ok(pet_service.remove(db, user["id"], pet_id), "宠物档案已删除")
