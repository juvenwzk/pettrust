"""M3 订单生命周期测试（原 test_orders.sh：22 项）。

覆盖：参数校验 / 归属校验 / 时段冲突 / 协议快照固化 / 接单 / 取消（2 小时规则 + 爽约）/
      角色视角列表过滤 / 状态日志留痕 / 越权。
"""

from datetime import date, timedelta

import pytest

from conftest import auth, create_order, create_pet, register

TOMORROW = (date.today() + timedelta(days=1)).isoformat()
DAY_AFTER = (date.today() + timedelta(days=2)).isoformat()


@pytest.fixture()
def scene(client):
    owner = register(client, nickname="订单测试宠主")
    sitter = register(client, role="sitter", nickname="订单测试S1")
    other_sitter = register(client, role="sitter", nickname="订单测试S2")
    for account in (sitter, other_sitter):
        client.put(
            "/api/sitters/profile",
            json={"region": "广州市天河区", "price_base": 35, "experience_years": 3},
            headers=auth(account["token"]),
        )
    pet = create_pet(client, owner["token"], name="订单测试猫")
    return {
        "owner": owner,
        "sitter": sitter,
        "other": other_sitter,
        "pet": pet,
        "sitter_id": sitter["user"]["id"],
        "pet_id": pet["id"],
    }


def make_order(client, scene, **overrides):
    payload = {
        "sitter_id": scene["sitter_id"],
        "pet_id": scene["pet_id"],
        "service_date": TOMORROW,
    }
    payload.update(overrides)
    return create_order(client, scene["owner"]["token"], **payload)


def test_create_rejects_past_date(client, scene):
    body = make_order(client, scene, service_date="2020-01-01")
    assert body["code"] == 4001
    assert "不能早于今天" in body["message"]


def test_create_rejects_invalid_slot(client, scene):
    body = make_order(client, scene, time_slot="midnight")
    assert body["code"] == 4001


def test_create_rejects_invalid_sitter_id(client, scene):
    body = make_order(client, scene, sitter_id=0)
    assert body["code"] == 4001


def test_create_rejects_short_address(client, scene):
    body = make_order(client, scene, address="短")
    assert body["code"] == 4001


def test_create_rejects_missing_door_method(client, scene):
    body = make_order(client, scene, door_method="")
    assert body["code"] == 4001


def test_create_requires_owner_role(client, scene):
    body = create_order(
        client,
        scene["sitter"]["token"],
        sitter_id=scene["sitter_id"],
        pet_id=scene["pet_id"],
        service_date=TOMORROW,
    )
    assert body["code"] == 4003


def test_create_success(client, scene):
    body = make_order(client, scene)
    assert body["code"] == 0
    data = body["data"]
    assert data["status"] == "pending"
    assert data["code"].startswith("PT")
    assert len(data["code"]) == 12  # PT + yyMMdd + 4 位序号
    assert data["price"] == 35.0
    assert data["time_slot_label"].startswith("上午")


def test_create_rejects_other_owner_pet(client, scene):
    stranger = register(client, nickname="别人的宠主")
    other_pet = create_pet(client, stranger["token"], name="别人的猫")
    body = make_order(client, scene, pet_id=other_pet["id"])
    assert body["code"] == 4003


def test_agreement_snapshot_frozen(client, scene):
    order = make_order(client, scene)["data"]
    detail = client.get(f"/api/orders/{order['id']}", headers=auth(scene["owner"]["token"])).json()["data"]

    assert len(detail["agreement"]["terms"]) == 9
    assert detail["agreement"]["pet"]["feeding_taboo"] == "不能吃鸡肝"
    assert detail["agreement"]["order"]["door_method"] == "密码锁 123456#"
    assert detail["agreement"]["version"] == "v1.0"
    assert detail["agreement"]["generated_at"].endswith("Z")


def test_status_log_first_entry(client, scene):
    order = make_order(client, scene)["data"]
    detail = client.get(f"/api/orders/{order['id']}", headers=auth(scene["owner"]["token"])).json()["data"]

    assert detail["status_log"][0]["note"].startswith("下单成功")
    assert detail["status_log"][0]["to_status"] == "pending"
    assert detail["status_log"][0]["operator_name"] == "订单测试宠主"
    assert detail["status_log"][0]["created_at"]


def test_time_slot_conflict_rejected(client, scene):
    assert make_order(client, scene)["code"] == 0
    body = make_order(client, scene)
    assert body["code"] == 4005
    assert "已被预约" in body["message"]


def test_same_day_other_slot_allowed(client, scene):
    assert make_order(client, scene)["code"] == 0
    body = make_order(client, scene, time_slot="afternoon")
    assert body["code"] == 0
    assert body["data"]["time_slot"] == "afternoon"


def test_detail_forbidden_for_non_party(client, scene):
    order = make_order(client, scene)["data"]
    body = client.get(f"/api/orders/{order['id']}", headers=auth(scene["other"]["token"])).json()
    assert body["code"] == 4003


def test_detail_not_found(client, scene):
    body = client.get("/api/orders/999999", headers=auth(scene["owner"]["token"])).json()
    assert body["code"] == 4004


def test_accept_by_other_sitter_forbidden(client, scene):
    order = make_order(client, scene)["data"]
    body = client.post(f"/api/orders/{order['id']}/accept", headers=auth(scene["other"]["token"])).json()
    assert body["code"] == 4003


def test_accept_success_and_double_accept(client, scene):
    order = make_order(client, scene)["data"]
    body = client.post(f"/api/orders/{order['id']}/accept", headers=auth(scene["sitter"]["token"])).json()
    assert body["code"] == 0
    assert body["data"]["status"] == "accepted"

    again = client.post(f"/api/orders/{order['id']}/accept", headers=auth(scene["sitter"]["token"])).json()
    assert again["code"] == 4005


def test_sitter_cancel_accepted_marks_defaulted(client, scene):
    order = make_order(client, scene)["data"]
    client.post(f"/api/orders/{order['id']}/accept", headers=auth(scene["sitter"]["token"]))
    body = client.post(f"/api/orders/{order['id']}/cancel", headers=auth(scene["sitter"]["token"])).json()

    assert body["code"] == 0
    assert body["data"]["status"] == "defaulted"
    assert body["data"]["cancel_reason"]


def test_owner_cancel_within_two_hours_is_free(client, scene):
    order = make_order(client, scene)["data"]
    body = client.post(f"/api/orders/{order['id']}/cancel", headers=auth(scene["owner"]["token"])).json()

    assert body["code"] == 0
    assert body["data"]["status"] == "canceled"
    assert "2 小时内免费" in body["data"]["cancel_reason"]


def test_list_scoped_by_role(client, scene):
    make_order(client, scene)
    make_order(client, scene, time_slot="afternoon")

    owner_list = client.get("/api/orders", headers=auth(scene["owner"]["token"])).json()["data"]
    assert owner_list["pagination"]["total"] >= 2

    other_list = client.get("/api/orders", headers=auth(scene["other"]["token"])).json()["data"]
    assert other_list["pagination"]["total"] == 0


def test_list_filters_by_status(client, scene):
    first = make_order(client, scene)["data"]
    client.post(f"/api/orders/{first['id']}/cancel", headers=auth(scene["owner"]["token"]))

    body = client.get(
        "/api/orders", params={"status": "canceled"}, headers=auth(scene["owner"]["token"])
    ).json()
    assert body["code"] == 0
    assert all(o["status"] == "canceled" for o in body["data"]["list"])


def test_list_requires_login(client):
    assert client.get("/api/orders").json()["code"] == 4002


def test_detail_exposes_sitter_phone_to_parties(client, scene):
    order = make_order(client, scene)["data"]
    detail = client.get(f"/api/orders/{order['id']}", headers=auth(scene["owner"]["token"])).json()["data"]
    assert detail["sitter_phone"] == scene["sitter"]["phone"]


def test_second_order_for_same_pet_allowed_on_other_day(client, scene):
    assert make_order(client, scene)["code"] == 0
    body = make_order(client, scene, service_date=DAY_AFTER)
    assert body["code"] == 0
