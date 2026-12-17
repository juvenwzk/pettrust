"""宠信 PetTrust · 报价规则

与前端 index.html 中的计算逻辑保持一致，服务端为准。
所有金额单位为人民币元，返回的 rows 为「费用明细」列表，便于前端直接渲染。
"""

CITY_KM = {
    "广州": 0, "佛山": 28, "东莞": 68, "深圳": 135, "珠海": 155, "中山": 88,
    "惠州": 145, "汕头": 390, "厦门": 640, "南昌": 780, "长沙": 690,
    "武汉": 980, "杭州": 1330, "上海": 1440, "成都": 1850, "西安": 1980, "北京": 2120,
}

WEIGHT_FACTOR = [1.0, 1.15, 1.32, 1.55]
WEIGHT_LABEL = ["5 公斤以内", "5 - 15 公斤", "15 - 30 公斤", "30 公斤以上"]

FOSTER_TIERS = {"78": 78, "108": 108, "158": 158}


def distance(from_city: str, to_city: str) -> int:
    """同城按 24 公里起步，跨城按城市里程表差值估算。"""
    if not from_city or not to_city:
        return 0
    if from_city == to_city:
        return 24
    return abs(CITY_KM.get(from_city, 0) - CITY_KM.get(to_city, 0))


def money(value: float) -> str:
    return "¥{:,.0f}".format(round(value))


def weight_index_of(weight_kg: float) -> int:
    if weight_kg <= 5:
        return 0
    if weight_kg <= 15:
        return 1
    if weight_kg <= 30:
        return 2
    return 3


def quote(service: str, from_city: str = "广州", to_city: str = "长沙",
          weight_index: int = 0, urgent: bool = False, tier: str = "108",
          days: int = 5, times: int = 6, pet_type: str = "dog") -> dict:
    """按服务类型计算参考价，返回明细行与合计。"""
    rows = []
    total = 0.0
    note = "参考价已含基础保险与平台服务费，不含特殊需求（如代购物品、临时加夜）。"
    km = distance(from_city, to_city)
    weight_index = max(0, min(3, int(weight_index)))
    days = max(1, min(90, int(days or 1)))
    times = max(1, min(60, int(times or 1)))

    if service == "ride":
        base = 168.0
        mile_fee = km * 1.15
        weight_fee = (base + mile_fee) * (WEIGHT_FACTOR[weight_index] - 1)
        safe = 20.0
        subtotal = base + mile_fee + weight_fee + safe
        rows.append(["起步价（含 10 公里）", money(base)])
        rows.append([f"里程费 · {km} 公里 × ¥1.15", money(mile_fee)])
        rows.append([f"体重系数 · {WEIGHT_LABEL[weight_index]} ×{WEIGHT_FACTOR[weight_index]}", money(weight_fee)])
        rows.append(["平台保障与保险", money(safe)])
        if urgent:
            extra = subtotal * 0.25
            rows.append(["加急调度（当日发车）+25%", money(extra)])
            subtotal += extra
        total = subtotal

    elif service == "foster":
        day_price = FOSTER_TIERS.get(str(tier), 108) * (0.85 if pet_type == "cat" else 1.0)
        pickup = 60.0
        total = day_price * days + pickup
        label = f"寄养日价 · {FOSTER_TIERS.get(str(tier), 108)} 元/天" + ("（猫 85 折）" if pet_type == "cat" else "")
        rows.append([label, f"{money(day_price)} × {days} 天"])
        rows.append(["寄养天数", f"{days} 天"])
        rows.append(["接送服务（可选）", money(pickup)])
        note = "连续寄养满 7 天按 95 折、满 15 天按 9 折结算，折扣在客服确认时体现。"

    elif service == "feed":
        per, traffic = 58.0, 20.0
        total = per * times + traffic
        rows.append(["单次上门 · ¥58", f"{money(per)} × {times} 次"])
        rows.append(["交通补贴", money(traffic)])
        if times >= 6:
            off = total * 0.1
            total -= off
            rows.append(["连续 6 次以上 9 折", "-" + money(off)])
        note = "每只宠物每次上门 40 分钟起，多一只加 20 元。"

    elif service == "escort":
        base = 168.0
        mile_fee = km * 1.6
        subtotal = base + mile_fee
        rows.append(["起步价（含 8 公里）", money(base)])
        rows.append([f"里程费 · {km} 公里 × ¥1.6", money(mile_fee)])
        if urgent:
            extra = subtotal * 0.3
            rows.append(["半小时加急 +30%", money(extra)])
            subtotal += extra
        total = subtotal
        note = "接送范围限同城及相邻城市，跨省接送请选择专车托运。"

    elif service == "health":
        rows.append(["健康档案建档", "免费"])
        rows.append(["疫苗 / 体检本转录", "¥30 / 次"])
        total = 0
        note = "档案服务对平台订单免费开放，单独建档收取 30 元转录费。"

    else:  # trust
        rows.append(["托付保障", "按订单金额 3% 计费"])
        total = 0
        note = "保障方案随订单自动附加，无需单独下单；如需提高保额请联系客服。"

    return {
        "service": service,
        "distance_km": km if service in ("ride", "escort") else 0,
        "rows": [{"label": label, "value": value} for label, value in rows],
        "total": int(round(total)),
        "total_text": money(total) if total else "面议 / 免费",
        "note": note,
    }
