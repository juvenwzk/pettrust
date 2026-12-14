"""安全相关：bcrypt 口令哈希 + JWT 签发/校验。

口令哈希与浏览器端 BCrypt 格式兼容（$2b$），可与原 Node 版数据互换。
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

from .config import get_settings

settings = get_settings()

# bcrypt 只处理前 72 字节，超出部分会被静默截断，这里显式截断避免实现差异
MAX_PASSWORD_BYTES = 72


def _encode(password: str) -> bytes:
    return str(password).encode("utf-8")[:MAX_PASSWORD_BYTES]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(_encode(password), bcrypt.gensalt(rounds=10)).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    if not password_hash:
        return False
    try:
        return bcrypt.checkpw(_encode(password), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_token(user: dict[str, Any]) -> str:
    """payload 与原版一致：{ id, role, nickname, exp }。"""
    now = datetime.now(timezone.utc)
    payload = {
        "id": user["id"],
        "role": user["role"],
        "nickname": user["nickname"],
        "iat": now,
        "exp": now + timedelta(days=settings.jwt_expires_days),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict[str, Any] | None:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError:
        return None
