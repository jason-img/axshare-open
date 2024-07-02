from fastapi import FastAPI

import config
from middleware import middleware_init
from router import add_routers
from event import add_event_handle


def generate_application() -> FastAPI:
    app = FastAPI(
        debug=config.IS_DEBUG,
        # openapi_url=config.OPENAPI_URL,
        # docs_url=config.DOCS_URL,
        # redoc_url=config.REDOC_URL,
        # title=config.DOCS_TITLE,
        version=config.API_VERSION,
        # description=config.API_DESC,
    )

    # 注入logger
    # logger = Logger.make_logger()
    # application.logger = logger

    middleware_init(app)

    # 添加事件处理
    add_event_handle(app)

    # 添加路由
    add_routers(app)

    return app


application = generate_application()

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

    uvicorn.run(application, host="127.0.0.1", port=8000)
