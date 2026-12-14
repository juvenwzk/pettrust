"""FastAPI 应用入口。

- 统一响应封装：{ code, message, data }，HTTP 状态码与原 Express 版一一对应
- 启动时自动建库建表（幂等）
- 若 client/dist 已构建，则同时托管前端静态资源（单进程演示）
"""

import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import get_settings
from .db import init_database
from .response import ApiError
from .routers import auth, orders, pets, sitters

settings = get_settings()
BASE_DIR = Path(__file__).resolve().parent.parent
logger = logging.getLogger("pettrust")

API_PREFIX = "/api"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_database()
    logger.info("MySQL 已就绪：%s:%s/%s", settings.mysql_host, settings.mysql_port, settings.mysql_database)
    yield


app = FastAPI(
    title="宠信 PetTrust API",
    description="宠物上门托管平台后端：实名档案 / 电子协议 / 打卡留证 / 双向评价",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """请求日志：方法 路径 耗时（开发期排查用）。"""
    start = time.perf_counter()
    response = await call_next(request)
    if request.url.path.startswith(API_PREFIX):
        cost = (time.perf_counter() - start) * 1000
        logger.info("%s %s -> %s %.0fms", request.method, request.url.path, response.status_code, cost)
    return response


# ---------------- 异常处理：统一成 { code, message, data } ----------------
@app.exception_handler(ApiError)
async def handle_api_error(_: Request, exc: ApiError):
    return JSONResponse(status_code=exc.status_code, content=exc.to_body())


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_: Request, exc: RequestValidationError):
    # 请求体/查询参数类型不符：等价于原版的参数校验失败
    return JSONResponse(
        status_code=400,
        content={"code": 4001, "message": "参数校验失败", "data": None},
    )


@app.exception_handler(StarletteHTTPException)
async def handle_http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        message = "接口不存在" if request.url.path.startswith(API_PREFIX) else str(exc.detail)
        return JSONResponse(status_code=404, content={"code": 4004, "message": message, "data": None})
    code = {401: 4002, 403: 4003}.get(exc.status_code, 4001)
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": code, "message": str(exc.detail), "data": None},
    )


@app.exception_handler(Exception)
async def handle_unexpected(request: Request, exc: Exception):
    logger.exception("未处理异常 %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500, content={"code": 5000, "message": "服务器内部错误", "data": None}
    )


# ---------------- 业务路由 ----------------
app.include_router(auth.router)
app.include_router(pets.router)
app.include_router(sitters.router)
app.include_router(orders.router)


@app.get("/api/health", tags=["系统"], summary="健康检查")
def health():
    from datetime import datetime

    return {"code": 0, "message": "ok", "data": {"name": "pettrust-server", "time": datetime.now().isoformat()}}


# ---------------- 前端静态托管（client/dist 存在时生效） ----------------
DIST_DIR = (BASE_DIR / settings.client_dist).resolve()
if DIST_DIR.is_dir():
    assets_dir = DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa_fallback(full_path: str):
        """history 路由回退：命中文件就返回文件，否则回 index.html。"""
        # 未匹配的 /api/* 仍应是 JSON 4004，而不是被前端页面兜住
        if f"/{full_path}".startswith(f"{API_PREFIX}/"):
            raise ApiError(4004, "接口不存在")
        target = (DIST_DIR / full_path).resolve()
        if full_path and target.is_file() and DIST_DIR in target.parents:
            return FileResponse(target)
        return FileResponse(DIST_DIR / "index.html")
