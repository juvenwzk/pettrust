"""`/api/orders` 路由：订单状态机 + 打卡留证 + 双向互评。

POST /            创建订单（owner）——时段冲突校验 + 协议快照固化
GET  /            订单列表（owner/sitter 视角过滤，?status=&page=）
GET  /{id}        订单详情（协议快照 + 状态时间线）
POST /{id}/accept 宠托师接单（pending -> accepted）
POST /{id}/cancel 取消（2 小时规则；宠托师取消已接单 => defaulted 爽约留痕）
POST /{id}/checkin 宠托师上门打卡（accepted -> servicing）
POST /{id}/finish  完结服务（servicing -> pending_review，无打卡不可完结）
GET  /{id}/checkin 查看打卡凭证（双方可见）
POST /{id}/review  提交互评（pending_review -> completed）
GET  /{id}/review  查看评价状态（互评完成前互不可见）
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import get_current_user, require_role
from ..response import ApiError, ok
from ..schemas import CheckinIn, OrderIn, ReviewIn
from ..services import checkin as checkin_service
from ..services import order as order_service
from ..services import review as review_service

router = APIRouter(
    prefix="/api/orders",
    tags=["订单"],
    dependencies=[Depends(get_current_user)],
)


def _as_dict(payload) -> dict:
    return payload.model_dump() if payload is not None else {}


@router.post("", summary="创建订单（owner）")
def create_order(
    payload: OrderIn | None = None,
    user: dict = Depends(require_role("owner")),
    db: Session = Depends(get_db),
):
    body = _as_dict(payload)
    invalid = order_service.validate_create_input(body)
    if invalid:
        raise ApiError(4001, invalid)
    created = order_service.create(db, user["id"], body)
    return ok(created, "下单成功，电子协议已生成并快照固化")


@router.get("", summary="订单列表（角色视角）")
def list_orders(
    status: str | None = Query(default=None),
    page: int = Query(default=1),
    pageSize: int = Query(default=6),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.get("role") not in ("owner", "sitter", "admin"):
        raise ApiError(4003)
    return ok(
        order_service.list_orders(
            db, user["id"], role=user["role"], status=status, page=page, page_size=pageSize
        )
    )


@router.get("/{order_id}", summary="订单详情")
def get_order(
    order_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return ok(order_service.get_detail_or_error(db, order_id, user["id"], user["role"]))


@router.post("/{order_id}/accept", summary="宠托师接单")
def accept_order(
    order_id: int,
    user: dict = Depends(require_role("sitter")),
    db: Session = Depends(get_db),
):
    return ok(order_service.accept(db, order_id, user["id"]), "已接单")


@router.post("/{order_id}/cancel", summary="取消订单")
def cancel_order(
    order_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return ok(
        order_service.cancel(db, order_id, user["id"], user["role"]), "订单已取消"
    )


@router.post("/{order_id}/checkin", summary="宠托师上门打卡")
def check_in(
    order_id: int,
    payload: CheckinIn | None = None,
    user: dict = Depends(require_role("sitter")),
    db: Session = Depends(get_db),
):
    data = checkin_service.check_in(db, order_id, user["id"], _as_dict(payload))
    return ok(data, "打卡留证成功，服务已开始")


@router.post("/{order_id}/finish", summary="完结服务")
def finish_order(
    order_id: int,
    user: dict = Depends(require_role("sitter")),
    db: Session = Depends(get_db),
):
    return ok(checkin_service.finish(db, order_id, user["id"]), "服务已完结，等待双方互评")


@router.get("/{order_id}/checkin", summary="查看打卡凭证")
def get_checkin(
    order_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = checkin_service.find_by_order(db, order_id, user["id"], user["role"])
    if data is None:
        raise ApiError(4004, "该订单暂无打卡记录")
    if data.get("forbidden"):
        raise ApiError(4003, "无权查看该订单打卡")
    return ok(data)


@router.post("/{order_id}/review", summary="提交互评")
def submit_review(
    order_id: int,
    payload: ReviewIn | None = None,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = review_service.submit(db, order_id, user["id"], user["role"], _as_dict(payload))
    message = "互评完成，订单已结束" if data["order"] else "评价已提交"
    return ok(data, message)


@router.get("/{order_id}/review", summary="查看评价状态")
def get_review(
    order_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    perm = review_service.can_view(db, order_id, user["id"], user["role"])
    if not perm["allowed"]:
        raise ApiError(perm["code"], perm["error"])
    return ok(review_service.view_for(db, order_id, user["id"]))
