"""演示数据种子（幂等，可重复执行）。

用法（在 server 目录下）：
    python -m app.seed

演示账号：
    宠主   13811112222 / owner123
    宠托师 13833334444 / sitter123
    管理员 13800000000 / admin123
"""

from sqlalchemy import select

from .db import get_session_factory, init_database
from .models import Pet, User
from .security import hash_password


def upsert_user(db, *, role, nickname, phone, password, extra=None) -> int:
    extra = extra or {}
    user = db.execute(select(User).where(User.phone == phone)).scalar_one_or_none()
    if user is not None:
        user.password_hash = hash_password(password)
        db.commit()
        print(f"[seed] 已重置密码: {phone}")
        return user.id

    user = User(
        role=role,
        nickname=nickname,
        phone=phone,
        password_hash=hash_password(password),
        real_name=extra.get("real_name"),
        avatar=extra.get("avatar"),
        region=extra.get("region"),
        bio=extra.get("bio"),
        price_base=extra.get("price_base"),
        price_per_km=extra.get("price_per_km"),
        experience_years=extra.get("experience_years"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"[seed] 创建用户: {phone} ({role})")
    return user.id


def upsert_pet(db, *, owner_id, name, species, extra=None) -> None:
    extra = extra or {}
    exists = db.execute(
        select(Pet.id).where(Pet.owner_id == owner_id, Pet.name == name)
    ).scalar_one_or_none()
    if exists:
        return
    db.add(
        Pet(
            owner_id=owner_id,
            name=name,
            species=species,
            breed=extra.get("breed"),
            age=extra.get("age"),
            gender=extra.get("gender", "unknown"),
            sterilized=1 if extra.get("sterilized") else 0,
            health_notes=extra.get("health_notes"),
            feeding_taboo=extra.get("feeding_taboo"),
        )
    )
    db.commit()
    print(f"[seed] 创建宠物: {name} (owner_id={owner_id})")


def main() -> None:
    init_database()
    session_factory = get_session_factory()
    with session_factory() as db:
        upsert_user(db, role="admin", nickname="平台管理员", phone="13800000000", password="admin123")
        owner_id = upsert_user(db, role="owner", nickname="演示宠主", phone="13811112222", password="owner123")
        upsert_user(
            db,
            role="sitter",
            nickname="陈小满",
            phone="13833334444",
            password="sitter123",
            extra={
                "real_name": "陈满",
                "region": "广州市白云区",
                "bio": "5 年养猫经验，自有 2 只布偶。上门喂养 + 铲屎 + 陪玩，国庆春节照常接单，服务全程拍照打卡。",
                "price_base": 35,
                "price_per_km": 5,
                "experience_years": 5,
            },
        )
        upsert_user(
            db,
            role="sitter",
            nickname="阿哲遛狗日记",
            phone="13855556666",
            password="sitter123",
            extra={
                "region": "广州市天河区",
                "bio": "大型犬专业户，家有金毛。日遛 2 次，风雨无阻，可视频连线遛狗过程。",
                "price_base": 40,
                "price_per_km": 4,
                "experience_years": 3,
            },
        )
        upsert_user(
            db,
            role="sitter",
            nickname="林医生助手",
            phone="13877778888",
            password="sitter123",
            extra={
                "region": "广州市海珠区",
                "bio": "宠物医院在职护士，可给药/注射/术后观察，慢性病宠物照护经验丰富。",
                "price_base": 60,
                "price_per_km": 6,
                "experience_years": 8,
            },
        )

        upsert_pet(
            db,
            owner_id=owner_id,
            name="煤球",
            species="cat",
            extra={
                "breed": "英国短毛猫",
                "age": 2,
                "gender": "male",
                "sterilized": True,
                "health_notes": "健康，每年 3 月体检",
                "feeding_taboo": "不能吃鸡肝，肠胃敏感",
            },
        )
        upsert_pet(
            db,
            owner_id=owner_id,
            name="豆豆",
            species="dog",
            extra={
                "breed": "柯基",
                "age": 3,
                "gender": "female",
                "sterilized": True,
                "health_notes": "髋关节略发育不良，避免剧烈跳跃",
                "feeding_taboo": "对牛肉过敏",
            },
        )

    print(
        "[seed] 完成。演示账号：\n"
        "  宠主 13811112222 / owner123\n"
        "  宠托师 13833334444 / sitter123\n"
        "  管理员 13800000000 / admin123"
    )


if __name__ == "__main__":
    main()
