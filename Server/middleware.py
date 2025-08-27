import time
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware

from config import IS_DEBUG
from log import log


def add_middleware(app: FastAPI):
    # 添加CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 允许所有源进行跨域请求，出于安全考虑，生产环境中应该限制为特定的源
        allow_credentials=True,  # 允许携带认证信息（cookies, HTTP认证及客户端SSL证明等）
        allow_methods=["*"],  # 允许所有HTTP方法
        allow_headers=["*"],  # 允许所有头部
    )

    if IS_DEBUG:
        app.add_middleware(RequestTimerMiddleware)


class RequestTimerMiddleware(BaseHTTPMiddleware):
    """
    接口耗时统计中间件
    """

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # 执行请求处理链
        response = await call_next(request)

        process_time = time.time() - start_time
        formatted_time = f"{process_time * 1000:.2f}ms"

        log.debug(f"{request.method} {request.url.path} - 耗时: {formatted_time}")

        # 可以添加到响应头中返回
        response.headers["X-Process-Time"] = formatted_time
        return response
