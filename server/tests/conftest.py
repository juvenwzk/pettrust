"""pytest 夹具：独立测试库 + TestClient + 通用注册工具。

测试使用独立数据库（默认 pettrust_test），不会污染演示库 pettrust。
可通过环境变量 MYSQL_TEST_DATABASE 覆盖。
"""

import itertools
import os

# 必须在导入 app 之前设置环境变量：app.config 在导入时读取
# 强制切到测试库，避免误连演示库把数据清空
os.environ["MYSQL_DATABASE"] = os.getenv("MYSQL_TEST_DATABASE", "pettrust_test")
os.environ.setdefault("JWT_SECRET", "pettrust-test-secret-key-at-least-32-bytes")
os.environ.setdefault("MYSQL_HOST", "127.0.0.1")
os.environ.setdefault("MYSQL_PORT", "3306")
os.environ.setdefault("MYSQL_USER", "root")
# MySQL 口令不写死：从 server/.env 或环境变量 MYSQL_PASSWORD 读取

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402

settings = get_settings()

TABLES_IN_DELETE_ORDER = [
    "reviews",
    "checkins",
    "order_status_log",
    "orders",
    "pets",
    "users",
]

_phone_counter = itertools.count(1000)
_phone_prefixes = itertools.cycle(["137", "138", "139", "136", "135"])


def unique_phone() -> str:
    """生成唯一 11 位手机号：3 位前缀 + 8 位序号。"""
    return f"{next(_phone_prefixes)}{next(_phone_counter):08d}"


@pytest.fixture(scope="session")
def engine():
    admin = create_engine(settings.mysql_url_without_db, future=True)
    with admin.connect() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{settings.mysql_database}` "
                "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
        conn.commit()
    admin.dispose()

    engine = create_engine(settings.mysql_url, future=True, pool_pre_ping=True)
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)


@pytest.fixture(scope="session")
def client(engine, session_factory):
    def override_get_db():
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def clean_database(engine):
    """每个用例前清空业务表，保证用例互不影响。"""
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        for table in TABLES_IN_DELETE_ORDER:
            conn.execute(text(f"DELETE FROM `{table}`"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    yield


# ---------------- 通用业务操作 ----------------
def register(client, role="owner", nickname="测试用户", password="pass123", phone=None) -> dict:
    payload = {
        "role": role,
        "nickname": nickname,
        "phone": phone or unique_phone(),
        "password": password,
    }
    response = client.post("/api/auth/register", json=payload)
    body = response.json()
    assert body["code"] == 0, f"注册失败: {body}"
    body["data"]["phone"] = payload["phone"]
    return body["data"]


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def create_pet(client, token, **overrides) -> dict:
    payload = {
        "name": "测试猫",
        "species": "cat",
        "breed": "英短",
        "age": 2,
        "gender": "female",
        "sterilized": True,
        "health_notes": "健康",
        "feeding_taboo": "不能吃鸡肝",
    }
    payload.update(overrides)
    body = client.post("/api/pets", json=payload, headers=auth(token)).json()
    assert body["code"] == 0, f"建档失败: {body}"
    return body["data"]


def fill_sitter_profile(client, token, **overrides) -> dict:
    payload = {
        "region": "广州市天河区",
        "bio": "养猫五年，可上门喂养与陪玩。",
        "price_base": 35,
        "price_per_km": 5,
        "experience_years": 3,
    }
    payload.update(overrides)
    body = client.put("/api/sitters/profile", json=payload, headers=auth(token)).json()
    assert body["code"] == 0, f"档案更新失败: {body}"
    return body["data"]


def create_order(client, token, *, sitter_id, pet_id, service_date, **overrides) -> dict:
    payload = {
        "sitter_id": sitter_id,
        "pet_id": pet_id,
        "service_date": service_date,
        "time_slot": "morning",
        "address": "白云区某某路 1 号 3 栋 502",
        "door_method": "密码锁 123456#",
    }
    payload.update(overrides)
    return client.post("/api/orders", json=payload, headers=auth(token)).json()
