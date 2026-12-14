"""M2 宠托师接口测试（原 test_sitters.sh：17 项）。

覆盖：公开列表/详情无需登录、关键词与分页、排序、档案校验、角色限制、评分占位。
"""

from conftest import auth, fill_sitter_profile, register


def test_public_list_without_login(client):
    register(client, role="sitter", nickname="公开宠托师")
    body = client.get("/api/sitters").json()
    assert body["code"] == 0
    assert "list" in body["data"]
    assert set(body["data"]["pagination"]) == {"page", "pageSize", "total", "totalPages"}


def test_public_list_only_sitters(client):
    register(client, role="owner", nickname="宠主不该出现")
    register(client, role="sitter", nickname="宠托师应出现")
    names = [s["nickname"] for s in client.get("/api/sitters", params={"pageSize": 20}).json()["data"]["list"]]
    assert "宠托师应出现" in names
    assert "宠主不该出现" not in names


def test_public_list_keyword_filter(client):
    fill_sitter_profile(
        client, register(client, role="sitter", nickname="关键词测试")["token"], region="佛山市禅城区"
    )
    body = client.get("/api/sitters", params={"q": "佛山"}).json()
    assert body["code"] == 0
    assert all("佛山" in (s["region"] or "") for s in body["data"]["list"])
    assert body["data"]["pagination"]["total"] >= 1


def test_public_list_pagination(client):
    body = client.get("/api/sitters", params={"page": 1, "pageSize": 1}).json()
    assert body["data"]["pagination"]["pageSize"] == 1
    assert body["data"]["pagination"]["page"] == 1


def test_public_list_page_size_clamped(client):
    body = client.get("/api/sitters", params={"pageSize": 100}).json()
    assert body["data"]["pagination"]["pageSize"] == 20


def test_public_list_orders_by_experience(client):
    junior = register(client, role="sitter", nickname="新手宠托师")
    senior = register(client, role="sitter", nickname="资深宠托师")
    fill_sitter_profile(client, junior["token"], experience_years=1)
    fill_sitter_profile(client, senior["token"], experience_years=9)

    names = [s["nickname"] for s in client.get("/api/sitters", params={"pageSize": 20}).json()["data"]["list"]]
    assert names.index("资深宠托师") < names.index("新手宠托师")


def test_public_list_rating_placeholder(client):
    sitter = register(client, role="sitter", nickname="无评价宠托师")
    row = client.get(f"/api/sitters/{sitter['user']['id']}").json()["data"]
    assert row["avg_rating"] is None
    assert row["review_count"] == 0


def test_public_detail_success(client):
    sitter = register(client, role="sitter", nickname="详情宠托师")
    body = client.get(f"/api/sitters/{sitter['user']['id']}").json()
    assert body["code"] == 0
    assert body["data"]["nickname"] == "详情宠托师"
    # 公开档案不暴露手机号
    assert "phone" not in body["data"]


def test_public_detail_not_found(client):
    assert client.get("/api/sitters/999999").json()["code"] == 4004


def test_public_detail_rejects_owner_account(client):
    owner = register(client, role="owner", nickname="不是宠托师")
    assert client.get(f"/api/sitters/{owner['user']['id']}").json()["code"] == 4004


def test_profile_update_success(client):
    sitter = register(client, role="sitter", nickname="档案宠托师")
    data = fill_sitter_profile(
        client,
        sitter["token"],
        region="广州市越秀区",
        bio="擅长猫咪喂养",
        price_base=48,
        price_per_km=6,
        experience_years=4,
    )
    assert data["region"] == "广州市越秀区"
    assert data["price_base"] == 48.0
    assert data["experience_years"] == 4


def test_profile_update_requires_sitter_role(client):
    owner = register(client, role="owner", nickname="宠主改档案")
    body = client.put(
        "/api/sitters/profile", json={"region": "广州市"}, headers=auth(owner["token"])
    ).json()
    assert body["code"] == 4003


def test_profile_update_requires_login(client):
    assert client.put("/api/sitters/profile", json={"region": "x"}).json()["code"] == 4002


def test_profile_rejects_price_out_of_range(client):
    sitter = register(client, role="sitter", nickname="报价越界")
    body = client.put(
        "/api/sitters/profile", json={"price_base": 10000}, headers=auth(sitter["token"])
    ).json()
    assert body["code"] == 4001


def test_profile_rejects_experience_out_of_range(client):
    sitter = register(client, role="sitter", nickname="经验越界")
    body = client.put(
        "/api/sitters/profile", json={"experience_years": 51}, headers=auth(sitter["token"])
    ).json()
    assert body["code"] == 4001


def test_profile_rejects_bad_avatar_url(client):
    sitter = register(client, role="sitter", nickname="头像非法")
    body = client.put(
        "/api/sitters/profile", json={"avatar": "ftp://example.com/a.png"}, headers=auth(sitter["token"])
    ).json()
    assert body["code"] == 4001


def test_profile_rejects_long_bio(client):
    sitter = register(client, role="sitter", nickname="简介超长")
    body = client.put(
        "/api/sitters/profile", json={"bio": "长" * 301}, headers=auth(sitter["token"])
    ).json()
    assert body["code"] == 4001


def test_profile_rejects_long_region(client):
    sitter = register(client, role="sitter", nickname="区域超长")
    body = client.put(
        "/api/sitters/profile", json={"region": "区" * 51}, headers=auth(sitter["token"])
    ).json()
    assert body["code"] == 4001
