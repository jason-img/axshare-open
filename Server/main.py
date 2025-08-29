from fastapi import FastAPI  # , Depends
from tortoise.contrib.fastapi import register_tortoise
import config
from middleware import add_middleware
from router import add_router
from logging import DEBUG, INFO
from log import Loggers, log


# from event import add_event_handle
# from Apps.user.services import get_current_active_user


def generate_application() -> FastAPI:
    if config.IS_DEBUG:
        _app = FastAPI(
            debug=True,
            # openapi_url=config.OPENAPI_URL,
            # docs_url=config.DOCS_URL,
            # redoc_url=config.REDOC_URL,
            # title=config.DOCS_TITLE,
            # dependencies=[Depends(get_current_active_user)],
            # description=config.API_DESC,
        )
    else:
        _app = FastAPI(
            debug=False,
            openapi_url=None,
            docs_url=None,
            redoc_url=None
        )

    # 添加中间件
    add_middleware(_app)

    # 添加事件处理
    # add_event_handle(_app)

    # 添加路由
    add_router(_app)

    return _app


app = generate_application()

# 注册tortoise
register_tortoise(
    app,
    config=config.TORTOISE_ORM,
    # 如果数据库为空，则自动生成表，生产环境不要开
    generate_schemas=config.IS_DEBUG,
    # 添加异常处理程序，生产环境不要开，会泄露调试信息
    add_exception_handlers=config.IS_DEBUG,
)

if __name__ == '__main__':
    log.debug(config.SYS_TYPE)

    import uvicorn

    c = uvicorn.Config(app, host="127.0.0.1", port=8000)
    server = uvicorn.Server(c)

    # 将uvicorn输出的全部让loguru管理
    Loggers.init_config(DEBUG if config.IS_DEBUG else INFO)

    server.run()
