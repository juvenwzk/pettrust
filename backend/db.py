"""SQLite 数据访问层：建表、种子数据、订单与留言的读写。

只依赖标准库 sqlite3，不需要额外安装驱动；
数据库文件与代码同级（backend/petturst.db），删掉即可重置。
"""

import sqlite3
from datetime import datetime
from pathlib import Path

from seed_data import SEED_ORDERS

DB_PATH = Path(__file__).with_name("petturst.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id           TEXT PRIMARY KEY,
    owner        TEXT NOT NULL,
    phone        TEXT NOT NULL,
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

CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(date DESC);
CREATE INDEX IF NOT EXISTS idx_orders_service ON orders(service_key);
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
        count = conn.execute("SELECT COUNT(*) AS c FROM orders").fetchone()["c"]
        if count == 0:
            conn.executemany(
                """INSERT INTO orders
                   (id, owner, phone, service_key, service_name, pet_type, breed, weight,
                    from_city, to_city, date, status, price, vaccine, note, created_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [row + (datetime.now().isoformat(timespec="seconds"),) for row in SEED_ORDERS],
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
               (id, owner, phone, service_key, service_name, pet_type, breed, weight,
                from_city, to_city, date, status, price, vaccine, note, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,'已预约',?,?,?,?)""",
            (
                order_id, data["owner"], data["phone"], data["service_key"], data["service_name"],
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
