"""生成首页中国地图 SVG 路径数据（DataV.GeoAtlas 底图，含台湾省/港澳/南海诸岛及南海断续线）"""
import json, math, urllib.request

SRC = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"
OUT = r"C:\Users\王照康\Desktop\宠信PetTrust-期末大作业-源码与开发痕迹(1)\static\js\china_map.js"

raw = urllib.request.urlopen(SRC, timeout=40).read().decode("utf-8")
data = json.loads(raw)


def merc(lon, lat):
    lat = max(min(lat, 84.0), -3.0)
    return math.radians(lon), math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def rings(geom):
    t, c = geom["type"], geom["coordinates"]
    if t == "Polygon":
        return c
    if t == "MultiPolygon":
        return [r for poly in c for r in poly]
    return []


land_rings, dash_rings = [], []
for f in data["features"]:
    g = f["geometry"]
    if f["properties"]["adcode"] == "100000_JD":
        dash_rings.extend(rings(g))
    elif g["type"] in ("Polygon", "MultiPolygon"):
        land_rings.extend(rings(g))

xs, ys = [], []
for r in land_rings + dash_rings:
    for lon, lat in r:
        x, y = merc(lon, lat)
        xs.append(x)
        ys.append(y)

minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
W = 1000.0
scale = W / (maxx - minx)
H = round((maxy - miny) * scale, 1)


def tx(p):
    x, y = merc(p[0], p[1])
    return ((x - minx) * scale, (maxy - y) * scale)


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    x1, y1 = pts[0]
    x2, y2 = pts[-1]
    dx, dy = x2 - x1, y2 - y1
    norm = math.hypot(dx, dy)
    best, idx = -1.0, 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        d = abs(dy * px - dx * py + x2 * y1 - y2 * x1) / norm if norm else math.hypot(px - x1, py - y1)
        if d > best:
            best, idx = d, i
    if best > eps:
        return rdp(pts[:idx + 1], eps)[:-1] + rdp(pts[idx:], eps)
    return [pts[0], pts[-1]]


def to_path(ring, eps, close=True):
    pts = [tx(p) for p in ring]
    if len(pts) > 4:
        pts = rdp(pts, eps)
    d = "M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return d + ("Z" if close else "")


land = "".join(to_path(r, 0.6) for r in land_rings if len(r) >= 4)
dash = "".join(to_path(r, 0.3) for r in dash_rings if len(r) >= 4)

CITIES = [
    ("北京", 116.41, 39.90, 8200, "r"),
    ("上海", 121.47, 31.23, 12900, "r"),
    ("杭州", 120.16, 30.29, 5900, "r"),
    ("成都", 104.07, 30.66, 4300, "l"),
    ("西安", 108.95, 34.26, 1700, "l"),
    ("武汉", 114.31, 30.59, 3600, "r"),
    ("长沙", 112.94, 28.23, 2900, "l"),
    ("厦门", 118.09, 24.48, 1500, "r"),
    ("汕头", 116.68, 23.35, 400, "r"),
    ("大湾区", 113.55, 22.85, 86400, "r"),
]

cities = []
for name, lon, lat, v, side in CITIES:
    x, y = tx((lon, lat))
    cities.append({"n": name, "x": round(x, 1), "y": round(y, 1), "v": v, "s": side})

labels = []
for text, lon, lat, anchor in [("南海诸岛", 113.4, 12.2, "middle"), ("台湾岛", 124.6, 23.2, "start")]:
    x, y = tx((lon, lat))
    labels.append({"t": text, "x": round(x, 1), "y": round(y, 1), "a": anchor})

js = (
    "/* 中国地图底图：阿里 DataV.GeoAtlas 行政区划（含台湾省、香港/澳门特别行政区、南海诸岛及南海断续线）\n"
    "   由 scripts/gen_china_map.py 生成，仅用于本课程项目示意，不作测绘与出版用途。 */\n"
    "var CNMAP = " + json.dumps({"w": W, "h": H, "land": land, "dash": dash,
                                 "cities": cities, "labels": labels},
                               ensure_ascii=False, separators=(",", ":")) + ";\n"
)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(js)

print("viewBox", W, H, "land", len(land), "dash", len(dash), "KB", round(len(js.encode()) / 1024, 1))
