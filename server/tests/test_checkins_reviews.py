"""M4 打卡留证 + 双向评价测试（原 test_checkins_reviews.sh：26 项）。

覆盖：打卡权限与状态门禁 / 参数校验 / 凭证双方可见 / 完结门禁 /
      互评遮蔽（防报复性差评）/ 互评完成自动完结 / 评分聚合。
"""

from datetime import date, timedelta

import pytest

from conftest import auth, create_order, create_pet, register

TOMORROW = (date.today() + timedelta(days=1)).isoformat()


@pytest.fixture()
def scene(client):
    owner = register(client, nickname="闭环测试宠主")
    sitter = register(client, role="sitter", nickname="闭环测试宠托师")
    other_sitter = register(client, role="sitter", nickname="闭环测试围观宠托师")
    for account in (sitter, other_sitter):
        client.put(
            "/api/sitters/profile",
            json={"region": "广州市天河区", "price_base": 40, "experience_years": 4},
            headers=auth(account["token"]),
        )
    pet = create_pet(client, owner["token"], name="闭环测试猫")
    return {
        "owner": owner,
        "sitter": sitter,
        "other": other_sitter,
        "pet": pet,
        "sitter_id": sitter["user"]["id"],
        "pet_id": pet["id"],
    }


def new_order(client, scene, *, accept=True):
    created = create_order(
        client,
        scene["owner"]["token"],
        sitter_id=scene["sitter_id"],
        pet_id=scene["pet_id"],
        service_date=TOMORROW,
    )
    assert created["code"] == 0, created
    order = created["data"]
    if accept:
        accepted = client.post(
            f"/api/orders/{order['id']}/accept", headers=auth(scene["sitter"]["token"])
        ).json()
        assert accepted["code"] == 0
        order = accepted["data"]
    return order


def do_checkin(client, scene, order_id, **overrides):
    payload = {
        "photos": ["https://example.com/a.jpg"],
        "tasks_checked": ["feeding", "water", "cleaning"],
        "note": "猫咪状态良好",
        "location_text": "白云区某某路 1 号",
    }
    payload.update(overrides)
    return client.post(
        f"/api/orders/{order_id}/checkin",
        json=payload,
        headers=auth(scene["sitter"]["token"]),
    ).json()


def to_pending_review(client, scene):
    order = new_order(client, scene)
    assert do_checkin(client, scene, order["id"])["code"] == 0
    body = client.post(
        f"/api/orders/{order['id']}/finish", headers=auth(scene["sitter"]["token"])
    ).json()
    assert body["code"] == 0
    return body["data"]


# ---------------- 打卡留证 ----------------
def test_checkin_requires_login(client, scene):
    order = new_order(client, scene)
    assert client.post(f"/api/orders/{order['id']}/checkin", json={}).json()["code"] == 4002


def test_checkin_rejected_before_accept(client, scene):
    order = new_order(client, scene, accept=False)
    body = do_checkin(client, scene, order["id"])
    assert body["code"] == 4005
    assert "须先接单" in body["message"]


def test_checkin_by_other_sitter_forbidden(client, scene):
    order = new_order(client, scene)
    body = client.post(
        f"/api/orders/{order['id']}/checkin",
        json={"photos": [], "tasks_checked": []},
        headers=auth(scene["other"]["token"]),
    ).json()
    assert body["code"] == 4003


def test_checkin_rejects_photos_not_list(client, scene):
    order = new_order(client, scene)
    assert do_checkin(client, scene, order["id"], photos="https://example.com/a.jpg")["code"] == 4001


def test_checkin_rejects_too_many_photos(client, scene):
    order = new_order(client, scene)
    photos = [f"https://example.com/{i}.jpg" for i in range(10)]
    assert do_checkin(client, scene, order["id"], photos=photos)["code"] == 4001


def test_checkin_rejects_unknown_task(client, scene):
    order = new_order(client, scene)
    body = do_checkin(client, scene, order["id"], tasks_checked=["feeding", "hug"])
    assert body["code"] == 4001
    assert "未知项目" in body["message"]


def test_checkin_rejects_long_note(client, scene):
    order = new_order(client, scene)
    assert do_checkin(client, scene, order["id"], note="备" * 501)["code"] == 4001


def test_checkin_success_transitions_to_servicing(client, scene):
    order = new_order(client, scene)
    body = do_checkin(client, scene, order["id"])

    assert body["code"] == 0
    assert body["data"]["order"]["status"] == "servicing"
    checkin = body["data"]["checkin"]
    assert checkin["tasks_checked"] == ["feeding", "water", "cleaning"]
    assert checkin["tasks_label"] == ["喂食", "换水", "清洁猫砂/犬舍"]
    assert checkin["photos"] == ["https://example.com/a.jpg"]
    assert checkin["created_at"]


def test_checkin_twice_rejected(client, scene):
    order = new_order(client, scene)
    assert do_checkin(client, scene, order["id"])["code"] == 0
    # 状态已转为 servicing，第二次打卡被状态门禁拦下（与状态机一致）
    body = do_checkin(client, scene, order["id"])
    assert body["code"] == 4005
    assert "不允许打卡" in body["message"]


def test_checkin_visible_to_owner(client, scene):
    order = new_order(client, scene)
    do_checkin(client, scene, order["id"])
    body = client.get(
        f"/api/orders/{order['id']}/checkin", headers=auth(scene["owner"]["token"])
    ).json()
    assert body["code"] == 0
    assert body["data"]["sitter_nickname"] == "闭环测试宠托师"


def test_checkin_forbidden_for_outsider(client, scene):
    order = new_order(client, scene)
    do_checkin(client, scene, order["id"])
    body = client.get(
        f"/api/orders/{order['id']}/checkin", headers=auth(scene["other"]["token"])
    ).json()
    assert body["code"] == 4003


def test_checkin_missing_returns_4004(client, scene):
    order = new_order(client, scene)
    body = client.get(
        f"/api/orders/{order['id']}/checkin", headers=auth(scene["owner"]["token"])
    ).json()
    assert body["code"] == 4004


# ---------------- 完结服务 ----------------
def test_finish_requires_servicing_state(client, scene):
    order = new_order(client, scene)
    body = client.post(
        f"/api/orders/{order['id']}/finish", headers=auth(scene["sitter"]["token"])
    ).json()
    assert body["code"] == 4005
    assert "须先打卡" in body["message"]


def test_finish_after_checkin_moves_to_pending_review(client, scene):
    order = new_order(client, scene)
    do_checkin(client, scene, order["id"])
    body = client.post(
        f"/api/orders/{order['id']}/finish", headers=auth(scene["sitter"]["token"])
    ).json()
    assert body["code"] == 0
    assert body["data"]["status"] == "pending_review"


def test_finish_by_owner_forbidden(client, scene):
    order = new_order(client, scene)
    do_checkin(client, scene, order["id"])
    body = client.post(
        f"/api/orders/{order['id']}/finish", headers=auth(scene["owner"]["token"])
    ).json()
    assert body["code"] == 4003


# ---------------- 双向评价 ----------------
def test_review_rejected_before_finish(client, scene):
    order = new_order(client, scene)
    body = client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5, "content": "太早了"},
        headers=auth(scene["owner"]["token"]),
    ).json()
    assert body["code"] == 4005
    assert "须先完结服务" in body["message"]


def test_review_rejects_invalid_rating(client, scene):
    order = to_pending_review(client, scene)
    for bad in (0, 6):
        body = client.post(
            f"/api/orders/{order['id']}/review",
            json={"rating": bad},
            headers=auth(scene["owner"]["token"]),
        ).json()
        assert body["code"] == 4001


def test_owner_review_masks_other_side(client, scene):
    order = to_pending_review(client, scene)
    body = client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5, "content": "照顾得很好"},
        headers=auth(scene["owner"]["token"]),
    ).json()

    assert body["code"] == 0
    review = body["data"]["review"]
    assert review["my_review"]["rating"] == 5
    assert review["other_review"]["revealed"] is False
    assert review["other_review"]["rating"] is None
    assert review["both_submitted"] is False


def test_sitter_cannot_see_owner_content_yet(client, scene):
    order = to_pending_review(client, scene)
    client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5, "content": "照顾得很好"},
        headers=auth(scene["owner"]["token"]),
    )
    body = client.get(
        f"/api/orders/{order['id']}/review", headers=auth(scene["sitter"]["token"])
    ).json()
    assert body["code"] == 0
    assert body["data"]["my_review"] is None
    assert body["data"]["other_review"]["revealed"] is False
    assert body["data"]["other_review"]["content"] is None


def test_duplicate_review_rejected(client, scene):
    order = to_pending_review(client, scene)
    client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 4},
        headers=auth(scene["owner"]["token"]),
    )
    body = client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 4},
        headers=auth(scene["owner"]["token"]),
    ).json()
    assert body["code"] == 4005
    assert "已评价过" in body["message"]


def test_both_reviews_complete_order(client, scene):
    order = to_pending_review(client, scene)
    client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5, "content": "专业"},
        headers=auth(scene["owner"]["token"]),
    )
    body = client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5, "content": "猫很乖"},
        headers=auth(scene["sitter"]["token"]),
    ).json()

    assert body["code"] == 0
    assert body["data"]["order"]["status"] == "completed"
    assert body["message"] == "互评完成，订单已结束"
    assert body["data"]["review"]["both_submitted"] is True


def test_reviews_revealed_after_both_submit(client, scene):
    order = to_pending_review(client, scene)
    client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5, "content": "专业"},
        headers=auth(scene["owner"]["token"]),
    )
    client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 4, "content": "猫很乖"},
        headers=auth(scene["sitter"]["token"]),
    )

    owner_view = client.get(
        f"/api/orders/{order['id']}/review", headers=auth(scene["owner"]["token"])
    ).json()["data"]
    assert owner_view["other_review"]["revealed"] is True
    assert owner_view["other_review"]["content"] == "猫很乖"
    assert owner_view["other_review"]["rating"] == 4


def test_review_forbidden_for_outsider(client, scene):
    order = to_pending_review(client, scene)
    body = client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5},
        headers=auth(scene["other"]["token"]),
    ).json()
    assert body["code"] == 4003


def test_review_view_forbidden_for_outsider(client, scene):
    order = to_pending_review(client, scene)
    body = client.get(
        f"/api/orders/{order['id']}/review", headers=auth(scene["other"]["token"])
    ).json()
    assert body["code"] == 4003


def test_rating_aggregated_into_sitter_profile(client, scene):
    order = to_pending_review(client, scene)
    client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 5, "content": "很专业"},
        headers=auth(scene["owner"]["token"]),
    )
    client.post(
        f"/api/orders/{order['id']}/review",
        json={"rating": 4},
        headers=auth(scene["sitter"]["token"]),
    )

    row = client.get(f"/api/sitters/{scene['sitter_id']}").json()["data"]
    assert row["avg_rating"] == 5.0  # 被评价方是宠托师，只算宠主给的 5 分
    assert row["review_count"] == 1


def test_status_log_records_full_chain(client, scene):
    order = to_pending_review(client, scene)
    detail = client.get(
        f"/api/orders/{order['id']}", headers=auth(scene["owner"]["token"])
    ).json()["data"]

    statuses = [entry["to_status"] for entry in detail["status_log"]]
    assert statuses == ["pending", "accepted", "servicing", "pending_review"]
