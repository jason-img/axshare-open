from fastapi import FastAPI, Depends
from tortoise import run_async
import config as cfg
from middleware import add_middleware
from router import add_router
from event import add_event_handle
from orm import init_db

# from Apps.user.service import get_current_active_user
# from Utils.logger import Logger


def generate_application() -> FastAPI:
    _app = FastAPI(
        debug=cfg.IS_DEBUG,
        # openapi_url=config.OPENAPI_URL,
        # docs_url=config.DOCS_URL,
        # redoc_url=config.REDOC_URL,
        # title=config.DOCS_TITLE,
        # dependencies=[Depends(get_current_active_user)],
        # description=config.API_DESC,
    )

    # 注入logger
    # _app.logger = Logger.make_logger()
    # 添加中间件
    add_middleware(_app)
    # 添加事件处理
    add_event_handle(_app)
    # 添加路由
    add_router(_app)
    # 初始化数据
    run_async(init_db())

    return _app


app = generate_application()

# 注册tortoise
# register_tortoise(
#     application,
#     config=config.TORTOISE_ORM,
#     # 如果数据库为空，则自动生成表，生产环境不要开
#     generate_schemas=config.IS_DEBUG,
#     # 添加异常处理程序，生产环境不要开，会泄露调试信息
#     add_exception_handlers=config.IS_DEBUG,
# )

if __name__ == '__main__':
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
