"""M2 宠物档案接口测试（原 test_pets.sh：16 项）。

覆盖：角色限制 / 建档校验 / 列表隔离 / 更新 / 删除 / 越权。
"""

from conftest import auth, create_pet, register


def test_pets_require_login(client):
    assert client.get("/api/pets").json()["code"] == 4002


def test_pets_require_owner_role(client):
    sitter = register(client, role="sitter", nickname="宠托师不能建宠")
    body = client.get("/api/pets", headers=auth(sitter["token"])).json()
    assert body["code"] == 4003


def test_create_pet_success(client):
    owner = register(client)
    pet = create_pet(client, owner["token"], name="煤球")
    assert pet["name"] == "煤球"
    assert pet["owner_id"] == owner["user"]["id"]
    assert pet["species"] == "cat"
    assert pet["sterilized"] == 1
    assert pet["health_notes"] == "健康"


def test_create_pet_requires_name(client):
    owner = register(client)
    body = client.post(
        "/api/pets", json={"name": "  ", "species": "cat"}, headers=auth(owner["token"])
    ).json()
    assert body["code"] == 4001


def test_create_pet_name_too_long(client):
    owner = register(client)
    body = client.post(
        "/api/pets", json={"name": "猫" * 21, "species": "cat"}, headers=auth(owner["token"])
    ).json()
    assert body["code"] == 4001


def test_create_pet_invalid_species(client):
    owner = register(client)
    body = client.post(
        "/api/pets", json={"name": "旺财", "species": "bird"}, headers=auth(owner["token"])
    ).json()
    assert body["code"] == 4001


def test_create_pet_age_out_of_range(client):
    owner = register(client)
    body = client.post(
        "/api/pets", json={"name": "旺财", "species": "dog", "age": 99}, headers=auth(owner["token"])
    ).json()
    assert body["code"] == 4001


def test_create_pet_age_not_integer(client):
    owner = register(client)
    body = client.post(
        "/api/pets", json={"name": "旺财", "species": "dog", "age": 2.5}, headers=auth(owner["token"])
    ).json()
    assert body["code"] == 4001


def test_create_pet_defaults_gender_unknown(client):
    owner = register(client)
    pet = create_pet(client, owner["token"], gender=None)
    assert pet["gender"] == "unknown"
    assert pet["age"] is None or isinstance(pet["age"], int)


def test_list_pets_only_mine(client):
    owner_a = register(client, nickname="宠主A")
    owner_b = register(client, nickname="宠主B")
    create_pet(client, owner_a["token"], name="A的猫")
    create_pet(client, owner_b["token"], name="B的猫")

    body = client.get("/api/pets", headers=auth(owner_a["token"])).json()
    assert body["code"] == 0
    assert len(body["data"]) == 1
    assert body["data"][0]["name"] == "A的猫"


def test_update_pet_success(client):
    owner = register(client)
    pet = create_pet(client, owner["token"], name="旧名字")
    body = client.put(
        f"/api/pets/{pet['id']}",
        json={"name": "新名字", "species": "cat", "age": 3, "sterilized": False},
        headers=auth(owner["token"]),
    ).json()
    assert body["code"] == 0
    assert body["data"]["name"] == "新名字"
    assert body["data"]["age"] == 3
    assert body["data"]["sterilized"] == 0


def test_update_pet_not_found(client):
    owner = register(client)
    body = client.put(
        "/api/pets/999999",
        json={"name": "不存在", "species": "cat"},
        headers=auth(owner["token"]),
    ).json()
    assert body["code"] == 4004


def test_update_others_pet_forbidden(client):
    owner_a = register(client, nickname="越权A")
    owner_b = register(client, nickname="越权B")
    pet = create_pet(client, owner_a["token"], name="别人的猫")
    body = client.put(
        f"/api/pets/{pet['id']}",
        json={"name": "我要改名", "species": "cat"},
        headers=auth(owner_b["token"]),
    ).json()
    assert body["code"] == 4003


def test_delete_pet_success(client):
    owner = register(client)
    pet = create_pet(client, owner["token"], name="待删除")
    body = client.delete(f"/api/pets/{pet['id']}", headers=auth(owner["token"])).json()
    assert body["code"] == 0
    assert body["data"]["deleted"] is True
    assert client.get("/api/pets", headers=auth(owner["token"])).json()["data"] == []


def test_delete_others_pet_forbidden(client):
    owner_a = register(client, nickname="删除A")
    owner_b = register(client, nickname="删除B")
    pet = create_pet(client, owner_a["token"], name="不许删")
    body = client.delete(f"/api/pets/{pet['id']}", headers=auth(owner_b["token"])).json()
    assert body["code"] == 4003


def test_delete_pet_with_orders_blocked(client):
    """MySQL 外键生效后，被订单引用的宠物不可删除（比 SQLite 版更严格）。"""
    from conftest import create_order

    owner = register(client)
    sitter = register(client, role="sitter", nickname="删宠物宠托师")
    pet = create_pet(client, owner["token"], name="有订单的猫")
    client.put(
        "/api/sitters/profile",
        json={"region": "广州市天河区", "price_base": 30},
        headers=auth(sitter["token"]),
    )
    created = create_order(
        client, owner["token"], sitter_id=sitter["user"]["id"], pet_id=pet["id"], service_date="2099-01-01"
    )
    assert created["code"] == 0
    body = client.delete(f"/api/pets/{pet['id']}", headers=auth(owner["token"])).json()
    assert body["code"] == 4005
