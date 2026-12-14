"""演示数据种子（幂等，可重复执行）。

用法（在 server 目录下）：
    python -m app.seed            # 灌入用户/宠物/订单一整套演示数据
    python -m app.seed --reset    # 先清空业务表再灌（慎用）

数据规模（够把列表页、工作台、评分聚合都填满）：
    12 位宠托师 / 6 位宠主 / 26 只宠物 / 60 笔订单
    订单覆盖全部 8 种状态，含打卡凭证与双向评价，
    宠托师的 avg_rating / review_count 由评价真实聚合而来。

演示账号：
    宠主   13811112222 / owner123
    宠托师 13833334444 / sitter123
    管理员 13800000000 / admin123
"""

import random
import sys
from datetime import date, datetime, timedelta

from sqlalchemy import delete, func, select

from .db import get_session_factory, init_database
from .models import Checkin, Order, OrderStatusLog, Pet, Review, User
from .security import hash_password
from .services.order import build_agreement_snapshot

RANDOM_SEED = 20261214

# ---------------------------------------------------------------- 静态数据

# (昵称, 区域, 简介, 基础价, 每公里, 经验年)
SITTERS = [
    ("陈小满", "广州市白云区",
     "5 年养猫经验，自有 2 只布偶。上门喂养 + 铲屎 + 陪玩，国庆春节照常接单，服务全程拍照打卡。", 35, 5, 5),
    ("阿哲遛狗日记", "广州市天河区",
     "大型犬专业户，家有金毛。日遛 2 次，风雨无阻，可视频连线遛狗过程。", 40, 4, 3),
    ("林医生助手", "广州市海珠区",
     "宠物医院在职护士，可给药/注射/术后观察，慢性病宠物照护经验丰富。", 60, 6, 8),
    ("周小鹿", "深圳市南山区",
     "专职宠托师，累计服务 300+ 单。每次上门拍 6 张照片发你，绝不敷衍。", 42, 8, 6),
    ("苏小满", "广州市越秀区",
     "只接猫咪单，家里三只猫，懂猫的脾气，怕生的猫也能慢慢哄好。", 33, 5, 4),
    ("黄小七", "佛山市禅城区",
     "自家养了两只柯基，遛狗经验丰富，中型犬也能轻松应对，节假日不休。", 30, 4, 2),
    ("吴一诺", "广州市番禺区",
     "在校学生兼职，时间灵活价格实惠，擅长猫咪喂养与猫砂清洁。", 25, 0, 1),
    ("郑小舟", "东莞市南城区",
     "有宠物美容师证书，上门可顺带做简单清洁护理，长毛猫打理很在行。", 38, 5, 3),
    ("何小满", "珠海市香洲区",
     "退伍军人，做事守时，每次打卡都拍完整的服务清单，从不漏项。", 44, 7, 4),
    ("梁小满", "深圳市福田区",
     "养过兔子与仓鼠，小宠也能照顾，上门前会详细问清饮食禁忌。", 36, 5, 2),
    ("许知遥", "广州市荔湾区",
     "自由插画师，居家办公时间充裕，可早晚各上门一次，适合幼猫幼犬。", 45, 6, 3),
    ("方予安", "广州市黄埔区",
     "前宠物店店长，熟悉常见猫犬品种习性，能处理基础应激反应。", 50, 6, 7),
]

# (昵称, 手机号)
OWNERS = [
    ("演示宠主", "13811112222"),
    ("王照康", "13866667777"),
    ("李思远", "13877779999"),
    ("张念安", "13888881111"),
    ("刘星野", "13899992222"),
    ("赵一禾", "13800003333"),
    ("孙沐", "13800004444"),
]

# 每个宠主的宠物：(名字, 物种, 品种, 年龄, 性别, 已绝育, 健康备注, 喂养禁忌)
PETS = [
    [
        ("煤球", "cat", "英国短毛猫", 2, "male", True, "健康，每年 3 月体检", "不能吃鸡肝，肠胃敏感"),
        ("豆豆", "dog", "柯基", 3, "female", True, "髋关节略发育不良，避免剧烈跳跃", "对牛肉过敏"),
        ("橘子", "cat", "中华田园猫", 4, "female", True, "轻微猫鼻支，换季打喷嚏", "不吃鱼腥味罐头"),
    ],
    [
        ("可乐", "dog", "金毛", 5, "male", True, "体重偏重，需控制零食", "不能喂鸡骨头"),
        ("团子", "cat", "布偶猫", 1, "male", False, "幼猫，需少食多餐", "乳糖不耐，不喝牛奶"),
    ],
    [
        ("奶糖", "dog", "比熊", 2, "female", True, "泪痕较重，需每日擦拭", "对鸡肉过敏"),
        ("芝麻", "cat", "蓝猫", 6, "male", True, "慢性肾病早期，需低蛋白饮食", "严禁高盐零食"),
        ("布丁", "other", "垂耳兔", 1, "female", False, "怕热，需保持通风", "不能喂生菜"),
    ],
    [
        ("年糕", "cat", "英短蓝白", 3, "female", True, "健康", "不吃冻干"),
        ("土豆", "dog", "柴犬", 4, "male", True, "怕打雷，需陪伴安抚", "对谷物过敏"),
        ("小满", "cat", "橘猫", 7, "male", True, "牙结石需定期清理", "不能吃太硬的粮"),
        ("阿黄", "dog", "中华田园犬", 8, "male", True, "老年犬，关节保养中", "不吃人类剩菜"),
    ],
    [
        ("雪球", "cat", "波斯猫", 5, "female", True, "长毛，每日需梳毛", "不吃含诱食剂的粮"),
        ("闪电", "dog", "哈士奇", 2, "male", False, "精力旺盛，需长时间遛弯", "对巧克力绝对禁止"),
        ("小灰", "other", "仓鼠", 1, "male", False, "夜行，白天尽量不打扰", "不能喂柑橘类"),
        ("可可", "cat", "美短", 4, "female", True, "已绝育，性格黏人", "不吃生肉"),
    ],
    [
        ("大白", "cat", "中华田园猫", 6, "male", True, "有轻微焦虑，怕陌生人", "不吃海鲜"),
        ("旺财", "dog", "拉布拉多", 3, "male", True, "胃口好，需控制食量", "不能喂洋葱"),
        ("咪咪", "cat", "三花", 9, "female", True, "高龄猫，需观察饮水与排尿", "只能吃处方粮"),
        ("豆芽", "other", "龙猫", 2, "female", False, "需定期沙浴", "不能喂新鲜蔬果"),
    ],
    [
        ("拿铁", "dog", "边牧", 4, "male", True, "高智商，需要互动游戏", "对乳制品过敏"),
        ("小七", "cat", "暹罗", 3, "female", True, "话多，喜欢陪玩", "不吃羊肉"),
        ("球球", "dog", "泰迪", 6, "female", True, "易低血糖，需按时喂食", "不吃甜食"),
        ("花卷", "cat", "金渐层", 1, "male", False, "幼猫，疫苗未打全", "不吃生食"),
        ("灰灰", "other", "鹦鹉", 2, "male", False, "会学人说话，需每日换水", "不能喂牛油果"),
        ("阿福", "dog", "土狗", 10, "male", True, "老年犬，行动缓慢", "不吃硬骨头"),
    ],
]

ADDRESSES = [
    "广州市天河区体育西路 1 号 3 栋 502",
    "广州市白云区机场路 88 号 A 座 1201",
    "广州市海珠区新港中路 350 号 2 栋 803",
    "深圳市南山区科技园南路 66 号 5 栋 1902",
    "佛山市禅城区季华五路 12 号 3 座 601",
    "广州市越秀区中山五路 21 号 8 楼 802",
]

DOOR_METHODS = [
    "密码锁 123456#，进门请换鞋",
    "钥匙放在门口消防栓箱内，用完请放回",
    "物业前台代管门禁卡，报房号即可",
    "密码锁 889900#，离开请确认反锁",
]

REVIEW_POOL = [
    ("照顾得很细致，回来猫状态很好，照片拍得也清楚。", 5),
    ("准时上门，打卡记录完整，会再约。", 5),
    ("整体不错，就是沟通回复稍慢一点。", 4),
    ("很专业，喂药和清洁都按要求做了，放心。", 5),
    ("狗狗很喜欢，遛弯回来还在摇尾巴。", 5),
    ("服务规范，细节到位，价格也合理。", 5),
    ("第一次约，体验比预期好，会推荐给朋友。", 5),
    ("有一点小插曲，但处理得及时，态度不错。", 4),
    ("认真负责，还顺手帮忙浇了花，谢谢。", 5),
    ("按时到岗，凭证齐全，值得信赖。", 5),
]

OWNER_REVIEW_TO_SITTER = [(c, r) for c, r in REVIEW_POOL]
SITTER_REVIEW_TO_OWNER = [
    ("宠物很配合，主人提前准备得很充分。", 5),
    ("沟通顺畅，禁忌交代得很清楚。", 5),
    ("家里干净整洁，猫也很乖。", 5),
    ("主人很好沟通，下次还愿意接。", 4),
]


def _dt(day: date, hour: int = 10, minute: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, 0)


def _reset(db) -> None:
    for model in (Review, Checkin, OrderStatusLog, Order):
        db.execute(delete(model))
    db.commit()
    print("[seed] 已清空订单/凭证/评价表")


def upsert_user(db, *, role, nickname, phone, password, extra=None) -> User:
    extra = extra or {}
    user = db.execute(select(User).where(User.phone == phone)).scalar_one_or_none()
    if user is None:
        user = User(role=role, nickname=nickname, phone=phone, password_hash=hash_password(password))
        db.add(user)
        print(f"[seed] 创建用户: {phone} ({role})")
    else:
        user.password_hash = hash_password(password)
        print(f"[seed] 已存在，重置密码: {phone}")
    user.role = role
    user.nickname = nickname
    user.real_name = extra.get("real_name")
    user.avatar = extra.get("avatar")
    user.region = extra.get("region")
    user.bio = extra.get("bio")
    user.price_base = extra.get("price_base")
    user.price_per_km = extra.get("price_per_km")
    user.experience_years = extra.get("experience_years")
    db.commit()
    db.refresh(user)
    return user


def upsert_pet(db, *, owner_id, name, species, extra=None) -> Pet:
    extra = extra or {}
    pet = db.execute(
        select(Pet).where(Pet.owner_id == owner_id, Pet.name == name)
    ).scalar_one_or_none()
    if pet is None:
        pet = Pet(owner_id=owner_id, name=name, species=species)
        db.add(pet)
        print(f"[seed] 创建宠物: {name}")
    pet.species = species
    pet.breed = extra.get("breed")
    pet.age = extra.get("age")
    pet.gender = extra.get("gender", "unknown")
    pet.sterilized = 1 if extra.get("sterilized") else 0
    pet.health_notes = extra.get("health_notes")
    pet.feeding_taboo = extra.get("feeding_taboo")
    db.commit()
    db.refresh(pet)
    return pet


def _add_logs(db, order: Order, final_status: str, created: datetime, owner: User, sitter: User) -> None:
    """按最终状态补齐状态流转日志（留痕原则）。"""
    chain = [("pending", owner, "下单成功，协议快照已固化", "下单成功")]
    if final_status in ("accepted", "servicing", "pending_review", "completed"):
        chain.append(("accepted", sitter, "宠托师接单", "宠托师接单"))
    if final_status in ("servicing", "pending_review", "completed"):
        chain.append(("servicing", sitter, "上门打卡留证", "宠托师上门打卡，开始服务"))
    if final_status in ("pending_review", "completed"):
        chain.append(("pending_review", sitter, "服务完成，等待双方互评", "服务完成，等待双方评价"))
    if final_status == "completed":
        chain.append(("completed", owner, "双方互评完成，订单结束", "双方互评完成，订单结束"))
    if final_status == "defaulted":
        chain.append(("accepted", sitter, "宠托师接单", "宠托师接单"))
        chain.append(("defaulted", sitter, "超 2 小时取消（已留痕）", "宠托师爽约取消"))
    if final_status == "canceled":
        chain.append(("canceled", owner, "下单 2 小时内免费取消", "取消订单"))

    prev = None
    for index, (to_status, operator, note, label) in enumerate(chain):
        log = OrderStatusLog(
            order_id=order.id,
            from_status=prev,
            to_status=to_status,
            operator_id=operator.id,
            note=note,
            created_at=created + timedelta(minutes=18 * index + 3),
        )
        db.add(log)
        prev = to_status


def main(reset: bool = False) -> None:
    init_database()
    rng = random.Random(RANDOM_SEED)
    session_factory = get_session_factory()

    with session_factory() as db:
        if reset:
            _reset(db)

        # ---------- 用户 ----------
        upsert_user(db, role="admin", nickname="平台管理员", phone="13800000000", password="admin123")

        owner_rows = []
        for nickname, phone in OWNERS:
            owner_rows.append(
                upsert_user(db, role="owner", nickname=nickname, phone=phone, password="owner123")
            )

        sitter_rows = []
        # 前三位沿用文档中的演示账号，其余自动生成
        demo_sitter_phones = ["13833334444", "13855556666", "13877778888"]
        for index, (nickname, region, bio, price_base, price_per_km, years) in enumerate(SITTERS):
            phone = (
                demo_sitter_phones[index]
                if index < len(demo_sitter_phones)
                else f"139{10000000 + index * 7919:08d}"
            )
            sitter_rows.append(
                upsert_user(
                    db,
                    role="sitter",
                    nickname=nickname,
                    phone=phone,
                    password="sitter123",
                    extra={
                        "region": region,
                        "bio": bio,
                        "price_base": price_base,
                        "price_per_km": price_per_km,
                        "experience_years": years,
                    },
                )
            )

        # ---------- 宠物 ----------
        owner_pets: list[list[Pet]] = []
        for index, owner in enumerate(owner_rows):
            pets = []
            for name, species, breed, age, gender, sterilized, health, taboo in PETS[index]:
                pets.append(
                    upsert_pet(
                        db,
                        owner_id=owner.id,
                        name=name,
                        species=species,
                        extra={
                            "breed": breed,
                            "age": age,
                            "gender": gender,
                            "sterilized": sterilized,
                            "health_notes": health,
                            "feeding_taboo": taboo,
                        },
                    )
                )
            owner_pets.append(pets)

        # ---------- 订单 ----------
        existing = db.execute(select(func.count(Order.id))).scalar_one()
        if existing:
            print(f"[seed] 已有 {existing} 笔订单，跳过订单生成（需要重建请加 --reset）")
            _print_summary(db)
            return

        today = date.today()
        # 状态分布：完成的占多数，其余各状态都有样本
        # 合计 60 笔：完成占一半，其余状态都留有样本
        status_pool = (
            ["completed"] * 30
            + ["pending_review"] * 7
            + ["servicing"] * 5
            + ["accepted"] * 7
            + ["pending"] * 7
            + ["canceled"] * 3
            + ["defaulted"] * 1
        )
        rng.shuffle(status_pool)

        code_seq: dict[str, int] = {}
        created_orders: list[tuple[Order, str]] = []

        for i, status in enumerate(status_pool):
            owner = owner_rows[i % len(owner_rows)]
            sitter = sitter_rows[(i * 5 + rng.randint(0, 3)) % len(sitter_rows)]
            pet = rng.choice(owner_pets[i % len(owner_pets)])

            # 已完成/已取消是过去时；待接单/已接单是将来时
            if status in ("completed", "canceled", "defaulted", "pending_review", "servicing"):
                service_day = today - timedelta(days=rng.randint(2, 45))
            else:
                service_day = today + timedelta(days=rng.randint(1, 12))

            created_day = service_day - timedelta(days=rng.randint(1, 7))
            created_at = _dt(created_day, rng.randint(9, 21), rng.choice([0, 12, 25, 37, 48]))

            code_key = created_day.strftime("%y%m%d")
            code_seq[code_key] = code_seq.get(code_key, 0) + 1
            code = f"PT{code_key}{code_seq[code_key]:04d}"

            slot = rng.choice(["morning", "afternoon", "evening"])
            address = ADDRESSES[i % len(ADDRESSES)]
            door = DOOR_METHODS[i % len(DOOR_METHODS)]
            price = sitter.price_base if sitter.price_base is not None else 0

            draft = {
                "code": code,
                "service_date": service_day.strftime("%Y-%m-%d"),
                "time_slot": slot,
                "address": address,
                "door_method": door,
                "price": price,
            }
            snapshot = build_agreement_snapshot(draft, sitter, pet)
            snapshot["generated_at"] = created_at.isoformat() + "Z"

            order = Order(
                code=code,
                owner_id=owner.id,
                sitter_id=sitter.id,
                pet_id=pet.id,
                service_date=service_day,
                time_slot=slot,
                address=address,
                door_method=door,
                price=price,
                status=status,
                agreement_snapshot=snapshot,
                cancel_reason=(
                    "下单 2 小时内免费取消" if status == "canceled"
                    else "超 2 小时取消（已留痕）" if status == "defaulted"
                    else None
                ),
                created_at=created_at,
            )
            db.add(order)
            db.flush()

            _add_logs(db, order, status, created_at, owner, sitter)
            created_orders.append((order, status))

        db.commit()

        # ---------- 打卡凭证 ----------
        for order, status in created_orders:
            if status not in ("servicing", "pending_review", "completed"):
                continue
            tasks = ["feeding", "water", "cleaning"]
            if rng.random() > 0.4:
                tasks.append("play")
            if rng.random() > 0.55:
                tasks.append("health_check")
            db.add(
                Checkin(
                    order_id=order.id,
                    sitter_id=order.sitter_id,
                    photos=[f"https://example.com/proof/{order.id}-{n}.jpg" for n in range(1, rng.randint(2, 5))],
                    tasks_checked=tasks,
                    note=rng.choice(["猫咪进食正常，已换水清理", "狗狗遛弯 20 分钟，状态很好", "宠物情绪稳定，无异常", "已完成喂食与清洁，附现场照片"]),
                    location_text=order.address[:18],
                    created_at=order.created_at + timedelta(hours=26),
                )
            )
        db.commit()

        # ---------- 双向评价 ----------
        for order, status in created_orders:
            if status not in ("pending_review", "completed"):
                continue
            content, rating = rng.choice(OWNER_REVIEW_TO_SITTER)
            reviewed_at = order.created_at + timedelta(hours=30)
            db.add(
                Review(
                    order_id=order.id,
                    reviewer_id=order.owner_id,
                    reviewer_role="owner",
                    reviewee_id=order.sitter_id,
                    rating=rating,
                    content=content,
                    created_at=reviewed_at,
                )
            )
            if status == "completed":
                s_content, s_rating = rng.choice(SITTER_REVIEW_TO_OWNER)
                db.add(
                    Review(
                        order_id=order.id,
                        reviewer_id=order.sitter_id,
                        reviewer_role="sitter",
                        reviewee_id=order.owner_id,
                        rating=s_rating,
                        content=s_content,
                        created_at=reviewed_at + timedelta(minutes=40),
                    )
                )
        db.commit()

    with session_factory() as db:
        _print_summary(db)


def _print_summary(db) -> None:
    counts = {
        "用户": db.execute(select(func.count(User.id))).scalar_one(),
        "宠托师": db.execute(select(func.count(User.id)).where(User.role == "sitter")).scalar_one(),
        "宠物": db.execute(select(func.count(Pet.id))).scalar_one(),
        "订单": db.execute(select(func.count(Order.id))).scalar_one(),
        "打卡凭证": db.execute(select(func.count(Checkin.id))).scalar_one(),
        "评价": db.execute(select(func.count(Review.id))).scalar_one(),
    }
    status_rows = db.execute(
        select(Order.status, func.count(Order.id)).group_by(Order.status)
    ).all()
    print("[seed] 完成：" + " / ".join(f"{k} {v}" for k, v in counts.items()))
    print("[seed] 订单状态：" + "，".join(f"{s} {c}" for s, c in status_rows))
    print(
        "[seed] 演示账号：\n"
        "  宠主   13811112222 / owner123\n"
        "  宠托师 13833334444 / sitter123\n"
        "  管理员 13800000000 / admin123"
    )


if __name__ == "__main__":
    main(reset="--reset" in sys.argv)


