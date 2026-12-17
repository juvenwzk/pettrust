"""SQLite 数据访问层：建表、种子数据、订单与留言的读写。

只依赖标准库 sqlite3，不需要额外安装驱动；
数据库文件与代码同级（backend/petturst.db），删掉即可重置。
"""

import hashlib
import secrets
import sqlite3
from datetime import datetime
from pathlib import Path

from seed_data import SEED_ORDERS, SERVICES

DB_PATH = Path(__file__).with_name("petturst.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id           TEXT PRIMARY KEY,
    owner        TEXT NOT NULL,
    phone        TEXT NOT NULL,
    user_id      INTEGER,
    service_key  TEXT NOT NULL,
    service_name TEXT NOT NULL,
    pet_type     TEXT NOT NULL,
    breed        TEXT NOT NULL,
    weight       REAL NOT NULL,
    from_city    TEXT NOT NULL,
    to_city      TEXT NOT NULL,
    date         TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT '已预约',
    price        INTEGER NOT NULL DEFAULT 0,
    vaccine      TEXT DEFAULT '',
    note         TEXT DEFAULT '',
    created_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    phone      TEXT NOT NULL,
    content    TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL UNIQUE,
    nickname   TEXT NOT NULL,
    phone      TEXT NOT NULL,
    pwd_hash   TEXT NOT NULL,
    salt       TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token      TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(date DESC);
CREATE INDEX IF NOT EXISTS idx_orders_service ON orders(service_key);
CREATE INDEX IF NOT EXISTS idx_orders_phone ON orders(phone);
"""


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """建表并在首次启动时写入演示订单。"""
    conn = connect()
    try:
        conn.executescript(SCHEMA)
        # 兼容旧库：已有 petturst.db 缺少 orders.user_id 时补列（订单归属账号）
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(orders)").fetchall()]
        if "user_id" not in cols:
            conn.execute("ALTER TABLE orders ADD COLUMN user_id INTEGER")
        # 服务名统一以 SERVICES 为准：旧库里的「家庭寄养 / 健康档案」等简写按 service_key 纠正
        for s in SERVICES:
            conn.execute(
                "UPDATE orders SET service_name = ? WHERE service_key = ? AND service_name <> ?",
                (s["name"], s["key"], s["name"]),
            )
        count = conn.execute("SELECT COUNT(*) AS c FROM orders").fetchone()["c"]
        if count == 0:
            conn.executemany(
                """INSERT INTO orders
                   (id, owner, phone, service_key, service_name, pet_type, breed, weight,
                    from_city, to_city, date, status, price, vaccine, note, created_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [row + (datetime.now().isoformat(timespec="seconds"),) for row in SEED_ORDERS],
            )
        # 演示账号：kangcode / pt123456（手机号与部分种子订单一致，便于体验删除功能）
        users = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
        if users == 0:
            salt = secrets.token_hex(8)
            conn.execute(
                """INSERT INTO users (username, nickname, phone, pwd_hash, salt, created_at)
                   VALUES (?,?,?,?,?,?)""",
                (
                    "kangcode", "王同学", "13800138000",
                    hash_password("pt123456", salt), salt,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
        conn.commit()
    finally:
        conn.close()


def row_to_dict(row: sqlite3.Row) -> dict:
    return {k: row[k] for k in row.keys()}


def next_order_id(date_str: str) -> str:
    """按日期生成订单号：PT + yymmdd + 4 位流水，例如 PT2612170125。"""
    compact = date_str.replace("-", "")
    prefix = "PT" + compact[2:]
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT id FROM orders WHERE id LIKE ? ORDER BY id DESC LIMIT 1", (prefix + "%",)
        ).fetchall()
        seq = 101
        if rows:
            try:
                seq = int(rows[0]["id"][-4:]) + 1
            except ValueError:
                seq = 101
        return f"{prefix}{seq:04d}"
    finally:
        conn.close()


def list_orders(service: str = "", keyword: str = "", limit: int = 50) -> list:
    sql = "SELECT * FROM orders"
    where, params = [], []
    if service:
        where.append("(service_name LIKE ? OR service_key = ?)")
        params += [service + "%", service]
    if keyword:
        where.append("(id LIKE ? OR breed LIKE ? OR from_city LIKE ? OR to_city LIKE ? OR owner LIKE ?)")
        like = f"%{keyword}%"
        params += [like, like, like, like, like]
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY date DESC, id DESC LIMIT ?"
    params.append(max(1, min(200, limit)))

    conn = connect()
    try:
        return [row_to_dict(r) for r in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()


def get_order(order_id: str):
    conn = connect()
    try:
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        return row_to_dict(row) if row else None
    finally:
        conn.close()


def create_order(data: dict) -> dict:
    order_id = next_order_id(data["date"])
    now = datetime.now().isoformat(timespec="seconds")
    conn = connect()
    try:
        conn.execute(
            """INSERT INTO orders
               (id, owner, phone, user_id, service_key, service_name, pet_type, breed, weight,
                from_city, to_city, date, status, price, vaccine, note, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,'已预约',?,?,?,?)""",
            (
                order_id, data["owner"], data["phone"], data.get("user_id"),
                data["service_key"], data["service_name"],
                data["pet_type"], data["breed"], data["weight"], data["from_city"], data["to_city"],
                data["date"], data["price"], data.get("vaccine", ""), data.get("note", ""), now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        return row_to_dict(row)
    finally:
        conn.close()


def update_status(order_id: str, status: str):
    conn = connect()
    try:
        conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        conn.commit()
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        return row_to_dict(row) if row else None
    finally:
        conn.close()


def create_message(name: str, phone: str, content: str) -> int:
    conn = connect()
    try:
        cur = conn.execute(
            "INSERT INTO messages (name, phone, content, created_at) VALUES (?,?,?,?)",
            (name, phone, content, datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def order_stats() -> dict:
    conn = connect()
    try:
        total = conn.execute("SELECT COUNT(*) AS c FROM orders").fetchone()["c"]
        by_status = {
            r["status"]: r["c"]
            for r in conn.execute("SELECT status, COUNT(*) AS c FROM orders GROUP BY status").fetchall()
        }
        city_row = conn.execute(
            "SELECT COUNT(DISTINCT to_city) AS c FROM orders"
        ).fetchone()
        msg = conn.execute("SELECT COUNT(*) AS c FROM messages").fetchone()["c"]
        return {
            "orders": total,
            "messages": msg,
            "by_status": by_status,
            "cities_touched": city_row["c"],
        }
    finally:
        conn.close()


# ----------------------------------------------------------------- 删除订单
def delete_order(order_id: str) -> bool:
    conn = connect()
    try:
        cur = conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# ----------------------------------------------------------------- 账号与登录
def hash_password(password: str, salt: str) -> str:
    """加盐 SHA-256：课程作业够用，生产环境请换 bcrypt / argon2。"""
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def verify_password(password: str, salt: str, pwd_hash: str) -> bool:
    return secrets.compare_digest(hash_password(password, salt), pwd_hash)


def public_user(row) -> dict:
    """对外暴露的用户信息：不含盐与密码哈希。"""
    return {
        "id": row["id"],
        "username": row["username"],
        "nickname": row["nickname"],
        "phone": row["phone"],
    }


def create_user(username: str, nickname: str, phone: str, password: str) -> dict:
    salt = secrets.token_hex(8)
    conn = connect()
    try:
        conn.execute(
            """INSERT INTO users (username, nickname, phone, pwd_hash, salt, created_at)
               VALUES (?,?,?,?,?,?)""",
            (username, nickname, phone, hash_password(password, salt), salt,
             datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return row_to_dict(row)
    finally:
        conn.close()


def get_user_by_username(username: str):
    conn = connect()
    try:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return row_to_dict(row) if row else None
    finally:
        conn.close()


def create_session(user_id: int) -> str:
    token = secrets.token_hex(16)
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO sessions (token, user_id, created_at) VALUES (?,?,?)",
            (token, user_id, datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()
        return token
    finally:
        conn.close()


def user_by_token(token: str):
    if not token:
        return None
    conn = connect()
    try:
        row = conn.execute(
            """SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id
               WHERE s.token = ?""",
            (token,),
        ).fetchone()
        return row_to_dict(row) if row else None
    finally:
        conn.close()


def delete_session(token: str) -> None:
    conn = connect()
    try:
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
    finally:
        conn.close()
