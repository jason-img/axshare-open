from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware


def middleware_init(app: FastAPI):
    # 添加CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 允许所有源进行跨域请求，出于安全考虑，生产环境中应该限制为特定的源
        allow_credentials=True,  # 允许携带认证信息（cookies, HTTP认证及客户端SSL证明等）
        allow_methods=["*"],  # 允许所有HTTP方法
        allow_headers=["*"],  # 允许所有头部
    )