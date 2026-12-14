"""FastAPI 依赖：数据库会话、登录态解析、角色白名单。"""

from collections.abc import Callable
from typing import Any

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .db import get_db
from .response import ApiError
from .security import decode_token

# auto_error=False：无 Authorization 头时不抛 FastAPI 默认 403，交给业务返回 4002
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict[str, Any]:
    if credentials is None or not credentials.credentials:
        raise ApiError(4002, "未登录或登录已过期")
    payload = decode_token(credentials.credentials)
    if not payload or "id" not in payload:
        raise ApiError(4002, "未登录或登录已过期")
    return payload


def require_role(*roles: str) -> Callable[..., dict[str, Any]]:
    """角色白名单依赖，用法：Depends(require_role("owner"))。"""

    def _checker(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        if user.get("role") not in roles:
            raise ApiError(4003, f"该操作仅允许角色 [{'/'.join(roles)}] 执行")
        return user

    return _checker


__all__ = ["get_db", "get_current_user", "require_role", "Session"]
