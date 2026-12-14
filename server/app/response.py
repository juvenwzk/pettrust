"""统一响应格式与业务异常。

响应体与 HTTP 状态码映射与原 Express 版完全一致：
  { "code": 0, "message": "ok", "data": ... }
  code: 0 成功；4001 参数错误；4002 未登录；4003 无权限；4004 不存在；4005 状态冲突；5000 服务端错误
"""

from typing import Any

CODE_MESSAGES: dict[int, str] = {
    0: "ok",
    4001: "参数校验失败",
    4002: "未登录或登录已过期",
    4003: "无权限执行此操作",
    4004: "资源不存在",
    4005: "状态冲突，不允许该操作",
    5000: "服务器内部错误",
}


def http_status(code: int) -> int:
    if code >= 5000:
        return 500
    if code >= 4000:
        return 401 if code == 4002 else 403 if code == 4003 else 404 if code == 4004 else 400
    return 500


def ok(data: Any = None, message: str = "ok") -> dict[str, Any]:
    return {"code": 0, "message": message, "data": data}


class ApiError(Exception):
    """业务异常：由全局异常处理器转换为统一响应体。"""

    def __init__(self, code: int, message: str | None = None):
        self.code = code
        self.message = message or CODE_MESSAGES.get(code, "未知错误")
        super().__init__(self.message)

    @property
    def status_code(self) -> int:
        return http_status(self.code)

    def to_body(self) -> dict[str, Any]:
        return {"code": self.code, "message": self.message, "data": None}
