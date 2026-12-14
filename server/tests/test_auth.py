"""M1 认证接口测试（原 test_auth.sh：10 项）。"""

from conftest import auth, register, unique_phone


def test_register_owner_success(client):
    phone = unique_phone()
    body = client.post(
        "/api/auth/register",
        json={"role": "owner", "nickname": "认证测试宠主", "phone": phone, "password": "pass123"},
    ).json()

    assert body["code"] == 0
    assert body["data"]["user"]["role"] == "owner"
    assert body["data"]["user"]["phone"] == phone
    assert body["data"]["token"]
    # 对外用户对象不得包含口令哈希
    assert "password_hash" not in body["data"]["user"]


def test_register_sitter_success(client):
    body = client.post(
        "/api/auth/register",
        json={"role": "sitter", "nickname": "认证测试宠托师", "phone": unique_phone(), "password": "pass123"},
    ).json()
    assert body["code"] == 0
    assert body["data"]["user"]["role"] == "sitter"


def test_register_duplicate_phone_rejected(client):
    phone = unique_phone()
    payload = {"role": "owner", "nickname": "重复手机号", "phone": phone, "password": "pass123"}
    client.post("/api/auth/register", json=payload)
    body = client.post("/api/auth/register", json=payload).json()
    assert body["code"] == 4001
    assert "已注册" in body["message"]


def test_register_invalid_role_rejected(client):
    body = client.post(
        "/api/auth/register",
        json={"role": "admin", "nickname": "非法角色", "phone": unique_phone(), "password": "pass123"},
    ).json()
    assert body["code"] == 4001


def test_register_short_nickname_rejected(client):
    body = client.post(
        "/api/auth/register",
        json={"role": "owner", "nickname": "短", "phone": unique_phone(), "password": "pass123"},
    ).json()
    assert body["code"] == 4001


def test_register_bad_phone_rejected(client):
    body = client.post(
        "/api/auth/register",
        json={"role": "owner", "nickname": "手机号错误", "phone": "12345", "password": "pass123"},
    ).json()
    assert body["code"] == 4001


def test_register_short_password_rejected(client):
    body = client.post(
        "/api/auth/register",
        json={"role": "owner", "nickname": "密码太短", "phone": unique_phone(), "password": "123"},
    ).json()
    assert body["code"] == 4001


def test_login_success(client):
    account = register(client, nickname="登录测试")
    body = client.post(
        "/api/auth/login", json={"phone": account["phone"], "password": "pass123"}
    ).json()
    assert body["code"] == 0
    assert body["data"]["token"]
    assert body["data"]["user"]["phone"] == account["phone"]


def test_login_wrong_password_rejected(client):
    account = register(client, nickname="密码错误")
    body = client.post(
        "/api/auth/login", json={"phone": account["phone"], "password": "wrong-pass"}
    ).json()
    assert body["code"] == 4001


def test_login_unknown_phone_rejected(client):
    body = client.post(
        "/api/auth/login", json={"phone": unique_phone(), "password": "pass123"}
    ).json()
    assert body["code"] == 4001


def test_me_requires_token(client):
    body = client.get("/api/auth/me").json()
    assert body["code"] == 4002


def test_me_with_invalid_token(client):
    body = client.get("/api/auth/me", headers=auth("not-a-real-token")).json()
    assert body["code"] == 4002


def test_me_returns_current_user(client):
    account = register(client, nickname="当前用户")
    body = client.get("/api/auth/me", headers=auth(account["token"])).json()
    assert body["code"] == 0
    assert body["data"]["phone"] == account["phone"]
    assert "password_hash" not in body["data"]


def test_unknown_api_returns_4004(client):
    body = client.get("/api/not-exists").json()
    assert body["code"] == 4004
    assert body["message"] == "接口不存在"
