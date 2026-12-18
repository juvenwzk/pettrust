"""生成首页中国地图 SVG 路径数据

- 中国：阿里 DataV.GeoAtlas 行政区划（含台湾省/港澳/南海诸岛及南海断续线）
- 周边国家：ECharts world.json（仅作方位参照，灰色淡描边）
输出：frontend/src/data/chinaMap.js → export const CNMAP = {w,h,land,dash,nb,cities,labels,countries}
"""
import json, math, os, urllib.request

SRC_CN = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"
SRC_WORLD = "https://cdn.jsdelivr.net/gh/nvkelso/natural-earth-vector@master/geojson/ne_50m_admin_0_countries.geojson"
SRC_WORLD_FALLBACK = "https://cdn.jsdelivr.net/npm/echarts@4.9.0/map/json/world.json"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "src", "data", "chinaMap.js")
CACHE_DIR = os.path.join(os.environ.get("TEMP", r"C:\temp"), "petturst_map")

# 画幅：经度 66.5~142.5、纬度 0.5~56（比中国本域各留出约 6~7 度，放得下周边国家）
LON0, LON1, LAT0, LAT1 = 66.5, 142.5, 0.5, 56.0

os.makedirs(CACHE_DIR, exist_ok=True)


def fetch(url, name):
    path = os.path.join(CACHE_DIR, name)
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    raw = urllib.request.urlopen(url, timeout=120).read().decode("utf-8")
    open(path, "w", encoding="utf-8").write(raw)
    return json.loads(raw)


cn = fetch(SRC_CN, "china.json")
try:
    world = fetch(SRC_WORLD, "ne_50m_countries.geojson")
    WORLD_KEY = "NAME"
except Exception:
    world = fetch(SRC_WORLD_FALLBACK, "world_echarts.json")
    WORLD_KEY = "name"


def merc(lon, lat):
    lat = max(min(lat, 84.0), -3.0)
    return math.radians(lon), math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


minx, _ = merc(LON0, LAT0)
maxx, _ = merc(LON1, LAT0)
_, topy = merc(LON0, LAT1)
_, boty = merc(LON0, LAT0)
W = 1000.0
scale = W / (maxx - minx)
H = round((topy - boty) * scale, 1)


def tx(p):
    x, y = merc(p[0], p[1])
    return ((x - minx) * scale, (topy - y) * scale)


def rings_of(geom):
    t, c = geom["type"], geom["coordinates"]
    if t == "Polygon":
        return c
    if t == "MultiPolygon":
        return [r for poly in c for r in poly]
    return []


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


def to_path(ring, eps):
    pts = [tx(p) for p in ring]
    if len(pts) > 4:
        pts = rdp(pts, eps)
    if len(pts) < 3:
        return ""
    return "M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


# ---------- 中国本土 ----------
land_rings, dash_rings = [], []
for f in cn["features"]:
    g = f["geometry"]
    if f["properties"]["adcode"] == "100000_JD":
        dash_rings.extend(rings_of(g))
    elif g["type"] in ("Polygon", "MultiPolygon"):
        land_rings.extend(rings_of(g))

land = "".join(to_path(r, 0.55) for r in land_rings if len(r) >= 4)
dash = "".join(to_path(r, 0.3) for r in dash_rings if len(r) >= 4)


# ---------- 周边国家 ----------
def clip_edge(pts, inside, cross):
    out = []
    n = len(pts)
    for i in range(n):
        cur, nxt = pts[i], pts[(i + 1) % n]
        cin, nin = inside(cur), inside(nxt)
        if cin:
            out.append(cur)
            if not nin:
                out.append(cross(cur, nxt))
        elif nin:
            out.append(cross(cur, nxt))
    return out


def clip_rect(ring):
    pts = [(p[0], p[1]) for p in ring]
    for edge in range(4):
        if not pts:
            return []
        if edge == 0:      # lon >= LON0
            pts = clip_edge(pts, lambda p: p[0] >= LON0,
                            lambda a, b: (LON0, a[1] + (b[1] - a[1]) * (LON0 - a[0]) / (b[0] - a[0])))
        elif edge == 1:    # lon <= LON1
            pts = clip_edge(pts, lambda p: p[0] <= LON1,
                            lambda a, b: (LON1, a[1] + (b[1] - a[1]) * (LON1 - a[0]) / (b[0] - a[0])))
        elif edge == 2:    # lat >= LAT0
            pts = clip_edge(pts, lambda p: p[1] >= LAT0,
                            lambda a, b: (a[0] + (b[0] - a[0]) * (LAT0 - a[1]) / (b[1] - a[1]), LAT0))
        else:              # lat <= LAT1
            pts = clip_edge(pts, lambda p: p[1] <= LAT1,
                            lambda a, b: (a[0] + (b[0] - a[0]) * (LAT1 - a[1]) / (b[1] - a[1]), LAT1))
    return pts


def ring_area(ring):
    s = 0.0
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[(i + 1) % len(ring)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


SKIP = {"China", "Taiwan", "Taiwan "}
nb_parts = []
for f in world["features"]:
    name = (f["properties"].get(WORLD_KEY) or "")
    if name in SKIP:
        continue
    for r in rings_of(f["geometry"]):
        if len(r) < 4:
            continue
        c = clip_rect(r)
        if len(c) < 3 or ring_area(c) < 0.12:   # 丢掉约 1 万平方公里以下的碎块，保持图面干净
            continue
        p = to_path(c, 0.75)
        if p:
            nb_parts.append(p)
nb = "".join(nb_parts)


# ---------- 城市点位 ----------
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

# ---------- 周边国家名称（灰字，不带底框；小国用小字号避免糊在一起） ----------
COUNTRIES = [
    ("俄罗斯", 97.0, 52.6, 19),
    ("蒙古", 104.0, 46.6, 19),
    ("哈萨克斯坦", 74.5, 46.4, 17),
    ("巴基斯坦", 73.2, 29.2, 16),
    ("印度", 77.5, 25.0, 19),
    ("尼泊尔", 83.2, 28.0, 13),
    ("不丹", 90.8, 27.3, 12),
    ("孟加拉国", 90.0, 23.4, 14),
    ("缅甸", 96.0, 20.6, 16),
    ("泰国", 100.0, 16.2, 16),
    ("老挝", 103.8, 19.3, 14),
    ("越南", 108.0, 14.6, 16),
    ("柬埔寨", 104.9, 12.4, 14),
    ("马来西亚", 102.0, 4.0, 15),
    ("菲律宾", 123.0, 12.4, 16),
    ("朝鲜", 126.4, 41.0, 13),
    ("韩国", 128.0, 35.4, 13),
    ("日本", 139.2, 37.2, 17),
]
countries = []
for text, lon, lat, fs in COUNTRIES:
    x, y = tx((lon, lat))
    countries.append({"t": text, "x": round(x, 1), "y": round(y, 1), "fs": fs})

js = (
    "/* 首页服务成果地图底图：中国（阿里 DataV.GeoAtlas，含台湾省/港澳/南海诸岛及南海断续线）\n"
    "   周边国家（ECharts world.json，灰色参照），由 scripts/gen_china_map.py 生成。\n"
    "   仅用于本课程项目示意，不作测绘、出版或行政界线依据。 */\n"
    "export const CNMAP = " + json.dumps({"w": W, "h": H, "land": land, "dash": dash, "nb": nb,
                                 "cities": cities, "labels": labels, "countries": countries},
                               ensure_ascii=False, separators=(",", ":")) + ";\n"
)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(js)

print("viewBox", W, H, "land", len(land), "dash", len(dash), "neighbors", len(nb),
      "KB", round(len(js.encode()) / 1024, 1))
