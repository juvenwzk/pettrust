"""订单业务层——项目核心：状态机 + 协议快照 + 全程留痕。

状态机（PRD §4）：
  pending ──宠托师接单──> accepted
  pending ──宠主取消──> canceled（2 小时内免费，超时记录违约备注）
  accepted ──宠主取消──> canceled
  accepted ──宠托师爽约──> defaulted
  accepted ──上门打卡──> servicing（强制打卡留证）
  servicing ──完结服务──> pending_review（无打卡不可完结）
  pending_review ──双方互评──> completed
每次流转写 order_status_log（操作人/前后状态/备注/时间）——留痕原则。
"""

import re
from datetime import date, datetime, timedelta, timezone
from typing import Any

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from ..models import Order, OrderStatusLog, Pet, User
from ..response import ApiError
from ..serializers import fmt_date, fmt_dt, num, order_summary
from . import review as review_service

TIME_SLOTS = {
    "morning": "上午（8:00-12:00）",
    "afternoon": "下午（12:00-18:00）",
    "evening": "晚间（18:00-22:00）",
}

# 状态机流转表：to <- from，由谁触发
TRANSITIONS: dict[str, dict[str, Any]] = {
    "pending>accepted": {"roles": ["sitter"], "label": "宠托师接单"},
    "pending>canceled": {"roles": ["owner", "sitter"], "label": "取消订单"},
    "accepted>canceled": {"roles": ["owner"], "label": "宠主取消（已接单）"},
    "accepted>defaulted": {"roles": ["sitter"], "label": "宠托师爽约取消"},
    "accepted>servicing": {"roles": ["sitter"], "label": "宠托师上门打卡，开始服务"},
    "servicing>pending_review": {"roles": ["sitter"], "label": "服务完成，等待双方评价"},
    "pending_review>completed": {"roles": ["owner", "sitter"], "label": "双方互评完成，订单结束"},
}

PROTOCOL_TERMS = [
    "一、服务内容：宠托师按约定日期与时段到宠主指定地址，依宠物档案完成喂食、换水、清洁及陪玩等上门照料服务。",
    "二、档案优先：宠托师在服务前已完整阅读宠物健康备注与喂养禁忌，因宠主未如实告知宠物健康状况导致的后果由宠主承担。",
    "三、进门方式：宠主应提供安全的进门方式（钥匙/密码/他人转交），服务结束应恢复原状；贵重物品请自行收纳。",
    "四、打卡留证：宠托师上门须完成服务打卡（时间戳 + 照片 + 服务清单逐项勾选），打卡记录双方可见，作为服务凭证。",
    "五、取消规则：下单后 2 小时内可免费取消；宠托师接单后取消视为爽约并记违约；超 2 小时取消将记录取消原因并留痕。",
    "六、紧急情况：宠物出现异常（拒食、呕吐、受伤等），宠托师应在 30 分钟内通知宠主；紧急医疗需求双方协商就近宠物医院，费用由责任方承担。",
    "七、服务边界：本服务不含宠物医疗行为（给药/注射须宠主书面授权并写入健康备注）；宠托师不对宠主屋内物品损耗承担非服务相关责任。",
    "八、争议处理：双方就服务产生争议时，应先协商；协商不成可发起平台争议流程，凭打卡记录与本协议快照裁定。",
    "九、协议效力：本协议在下单时生成并快照固化，订单存续期间作为双方权责依据；历史订单协议不随模板更新而变更。",
]

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def slot_label(slot: str | None) -> str:
    return TIME_SLOTS.get(slot or "", slot or "")


# ---------------- 订单号生成：PT + yyMMdd + 4 位当日序号 ----------------
def generate_order_code(db: Session) -> str:
    today = datetime.now()
    prefix = f"PT{today:%y%m%d}"
    for seq in range(1, 9999):
        code = f"{prefix}{seq:04d}"
        # 轻量防碰撞：已存在则序号 +1 重试
        exists = db.execute(select(Order.id).where(Order.code == code)).scalar_one_or_none()
        if not exists:
            return code
    raise ApiError(5000, "当日订单号耗尽")


# ---------------- 入参校验 ----------------
def validate_create_input(body: dict[str, Any]) -> str | None:
    sitter_id = body.get("sitter_id")
    pet_id = body.get("pet_id")
    service_date = body.get("service_date")
    time_slot = body.get("time_slot")
    address = body.get("address")
    door_method = body.get("door_method")

    def as_int(value: Any) -> int | None:
        try:
            n = float(value)
        except (TypeError, ValueError):
            return None
        return int(n) if n == int(n) else None

    s = as_int(sitter_id)
    if s is None or s <= 0:
        return "参数 sitter_id 不合法"
    p = as_int(pet_id)
    if p is None or p <= 0:
        return "参数 pet_id 不合法"
    if not DATE_RE.match(str(service_date or "")):
        return "服务日期格式应为 yyyy-MM-dd"
    try:
        wanted = date.fromisoformat(str(service_date))
    except ValueError:
        return "服务日期格式应为 yyyy-MM-dd"
    if wanted < date.today():
        return "服务日期不能早于今天"
    if time_slot not in TIME_SLOTS:
        return "时段参数不合法（morning/afternoon/evening）"
    if not address or len(str(address).strip()) < 5:
        return "上门地址至少 5 个字符"
    if len(str(address)) > 200:
        return "上门地址不能超过 200 字"
    if not door_method or len(str(door_method).strip()) < 2:
        return "请说明进门方式"
    if len(str(door_method)) > 200:
        return "进门方式说明不能超过 200 字"
    return None


# ---------------- 协议快照 ----------------
def build_agreement_snapshot(
    order: dict[str, Any], sitter: User, pet: Pet
) -> dict[str, Any]:
    generated_at = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return {
        "version": "v1.0",
        "generated_at": generated_at,
        "order": {
            "code": order["code"],
            "service_date": order["service_date"],
            "time_slot": slot_label(order["time_slot"]),
            "address": order["address"],
            "door_method": order["door_method"],
            "price": num(order["price"]),
        },
        "sitter": {
            "id": sitter.id,
            "nickname": sitter.nickname,
            "region": sitter.region,
            "price_base": num(sitter.price_base),
        },
        "pet": {
            "name": pet.name,
            "species": pet.species,
            "breed": pet.breed,
            "age": pet.age,
            "gender": pet.gender,
            "sterilized": bool(pet.sterilized),
            "health_notes": pet.health_notes,
            "feeding_taboo": pet.feeding_taboo,
        },
        "terms": PROTOCOL_TERMS,
    }


# ---------------- 创建订单 ----------------
def create(db: Session, owner_id: int, body: dict[str, Any]) -> dict:
    sitter_id = int(float(body["sitter_id"]))
    pet_id = int(float(body["pet_id"]))

    sitter = db.execute(
        select(User).where(User.id == sitter_id, User.role == "sitter")
    ).scalar_one_or_none()
    if sitter is None:
        raise ApiError(4004, "宠托师不存在")

    pet = db.get(Pet, pet_id)
    if pet is None:
        raise ApiError(4004, "宠物不存在")
    if pet.owner_id != owner_id:
        raise ApiError(4003, "只能为自己的宠物下单")

    service_date = date.fromisoformat(str(body["service_date"]))
    slot = str(body["time_slot"])

    # 时段冲突：同一宠托师同日同时段已有 pending/accepted 订单则拒绝
    conflict = db.execute(
        select(Order.code).where(
            Order.sitter_id == sitter.id,
            Order.service_date == service_date,
            Order.time_slot == slot,
            Order.status.in_(("pending", "accepted")),
        )
    ).scalar_one_or_none()
    if conflict:
        raise ApiError(4005, f"该宠托师当日该时段已被预约（订单 {conflict}）")

    price = sitter.price_base if sitter.price_base is not None else 0
    draft = {
        "code": generate_order_code(db),
        "service_date": service_date.strftime("%Y-%m-%d"),
        "time_slot": slot,
        "address": str(body["address"]).strip(),
        "door_method": str(body["door_method"]).strip(),
        "price": price,
    }
    snapshot = build_agreement_snapshot(draft, sitter, pet)

    order = Order(
        code=draft["code"],
        owner_id=owner_id,
        sitter_id=sitter.id,
        pet_id=pet.id,
        service_date=service_date,
        time_slot=slot,
        address=draft["address"],
        door_method=draft["door_method"],
        price=price,
        status="pending",
        agreement_snapshot=snapshot,
    )
    db.add(order)
    db.flush()
    log_status(db, order.id, None, "pending", owner_id, "下单成功，协议快照已固化")
    db.commit()
    db.refresh(order)
    return get_detail_or_error(db, order.id, owner_id, "owner")


# ---------------- 列表（角色视角过滤） ----------------
def list_orders(
    db: Session,
    user_id: int,
    *,
    role: str,
    status: str | None = None,
    page: Any = 1,
    page_size: Any = 6,
) -> dict:
    try:
        size = min(max(int(page_size or 6), 1), 20)
    except (TypeError, ValueError):
        size = 6
    try:
        current = max(int(page or 1), 1)
    except (TypeError, ValueError):
        current = 1

    where = [Order.sitter_id == user_id] if role == "sitter" else [Order.owner_id == user_id]
    if status:
        where.append(Order.status == status)

    total = db.execute(select(func.count(Order.id)).where(and_(*where))).scalar_one()

    rows = db.execute(
        select(Order, Pet.name, Pet.species, User.nickname)
        .join(Pet, Pet.id == Order.pet_id)
        .join(User, User.id == Order.sitter_id)
        .where(and_(*where))
        .order_by(Order.created_at.desc(), Order.id.desc())
        .limit(size)
        .offset((current - 1) * size)
    ).all()

    return {
        "list": [order_summary(o, pet_name, pet_species, sitter_nickname) for o, pet_name, pet_species, sitter_nickname in rows],
        "pagination": {
            "page": current,
            "pageSize": size,
            "total": total,
            "totalPages": -(-total // size) or 1,
        },
    }


# ---------------- 详情（含状态时间线） ----------------
def build_detail(db: Session, order: Order, viewer_id: int) -> dict:
    pet = db.get(Pet, order.pet_id)
    sitter = db.get(User, order.sitter_id)

    log_rows = db.execute(
        select(OrderStatusLog, User.nickname, User.role)
        .outerjoin(User, User.id == OrderStatusLog.operator_id)
        .where(OrderStatusLog.order_id == order.id)
        .order_by(OrderStatusLog.id.asc())
    ).all()
    status_log = [
        {
            "from_status": log.from_status,
            "to_status": log.to_status,
            "note": log.note,
            "created_at": fmt_dt(log.created_at),
            "operator_name": operator_name,
            "operator_role": operator_role,
        }
        for log, operator_name, operator_role in log_rows
    ]

    checkin = _checkin_for(db, order, viewer_id, _role_of(order, viewer_id))
    return {
        "id": order.id,
        "code": order.code,
        "owner_id": order.owner_id,
        "sitter_id": order.sitter_id,
        "pet_id": order.pet_id,
        "service_date": fmt_date(order.service_date),
        "time_slot": order.time_slot,
        "time_slot_label": slot_label(order.time_slot),
        "address": order.address,
        "door_method": order.door_method,
        "price": num(order.price),
        "status": order.status,
        "cancel_reason": order.cancel_reason,
        "created_at": fmt_dt(order.created_at),
        "pet_name": pet.name if pet else None,
        "pet_species": pet.species if pet else None,
        "pet_breed": pet.breed if pet else None,
        "pet_health_notes": pet.health_notes if pet else None,
        "pet_feeding_taboo": pet.feeding_taboo if pet else None,
        "sitter_nickname": sitter.nickname if sitter else None,
        "sitter_region": sitter.region if sitter else None,
        "sitter_phone": sitter.phone if sitter else None,
        "agreement": order.agreement_snapshot,
        "status_log": status_log,
        "checkin": checkin,
        "review": review_service.view_for(db, order.id, viewer_id),
    }


def _role_of(order: Order, viewer_id: int) -> str:
    """内部调用时推断查看者角色（详情/打卡/评价仅订单双方可见）。"""
    return "owner" if viewer_id == order.owner_id else "sitter"


def get_detail_or_error(db: Session, order_id: int, viewer_id: int, viewer_role: str) -> dict:
    order = db.get(Order, order_id)
    if order is None:
        raise ApiError(4004, "订单不存在")
    # 只有订单双方可看详情（含联系方式）
    if viewer_role != "admin" and viewer_id not in (order.owner_id, order.sitter_id):
        raise ApiError(4003, "无权查看该订单")
    detail = build_detail(db, order, viewer_id)
    return detail


def _checkin_for(db: Session, order: Order, viewer_id: int, viewer_role: str) -> dict | None:
    from . import checkin as checkin_service

    data = checkin_service.find_by_order(db, order.id, viewer_id, viewer_role)
    return None if (data is None or data.get("forbidden")) else data


# ---------------- 状态流转（统一收口） ----------------
def transition(
    db: Session,
    order_id: int,
    user_id: int,
    user_role: str,
    to_status: str,
    note: str | None = None,
) -> dict:
    order = db.get(Order, order_id)
    if order is None:
        raise ApiError(4004, "订单不存在")
    if user_role != "admin" and user_id not in (order.owner_id, order.sitter_id):
        raise ApiError(4003, "无权操作该订单")

    rule = TRANSITIONS.get(f"{order.status}>{to_status}")
    if rule is None:
        raise ApiError(4005, f"订单当前状态 {order.status} 不允许流转到 {to_status}")
    if user_role != "admin" and user_role not in rule["roles"]:
        raise ApiError(4003, f"该流转仅允许 {'/'.join(rule['roles'])} 操作")

    final_note = note or rule["label"]
    # 2 小时免费取消规则：仅对 pending 由宠主取消时计算
    if order.status == "pending" and to_status == "canceled" and user_role == "owner":
        within = datetime.now() - order.created_at <= timedelta(hours=2)
        final_note = "下单 2 小时内免费取消" if within else "超 2 小时取消（已留痕）"

    from_status = order.status
    order.status = to_status
    if to_status in ("canceled", "defaulted"):
        order.cancel_reason = final_note[:200]
    log_status(db, order_id, from_status, to_status, user_id, final_note)
    db.commit()
    db.refresh(order)
    return get_detail_or_error(db, order_id, user_id, user_role)


def log_status(
    db: Session,
    order_id: int,
    from_status: str | None,
    to_status: str,
    operator_id: int,
    note: str | None,
) -> None:
    db.add(
        OrderStatusLog(
            order_id=order_id,
            from_status=from_status,
            to_status=to_status,
            operator_id=operator_id,
            note=(note or "")[:200] or None,
        )
    )


# ---------------- 兼容角色语义的入口 ----------------
def accept(db: Session, order_id: int, user_id: int) -> dict:
    return transition(db, order_id, user_id, "sitter", "accepted")


def cancel(db: Session, order_id: int, user_id: int, user_role: str) -> dict:
    order = db.get(Order, order_id)
    # 宠托师取消「已接单」订单 => defaulted（爽约留痕）；其余场景走 canceled
    if user_role == "sitter" and order is not None and order.status == "accepted":
        return transition(db, order_id, user_id, "sitter", "defaulted")
    return transition(db, order_id, user_id, user_role, "canceled")
