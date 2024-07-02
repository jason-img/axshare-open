from fastapi import FastAPI

from config import IS_DEV, IS_DEBUG, GLOBAL_PREFIX
from Apps.user.api import router as user_router
from Apps.project.api import router as project_router
from Apps.file.api import router as file_router


def add_routers(app: FastAPI):
    if IS_DEV:
        from fastapi.staticfiles import StaticFiles
        from config import (
            STATIC_DIR,
            STATIC_PATH,
            UPLOAD_DIR,
            UPLOAD_PATH,
        )

        # 挂载静态文件
        app.mount(
            f"/{STATIC_PATH}", StaticFiles(directory=STATIC_DIR), name=STATIC_PATH
        )
        app.mount(
            f"/{UPLOAD_PATH}", StaticFiles(directory=UPLOAD_DIR), name=UPLOAD_PATH
        )
    if IS_DEBUG:
        from Apps.test.api import router as test_router
        app.include_router(test_router, prefix=f"{GLOBAL_PREFIX}/test", tags=["测试接口"])

    app.include_router(user_router, prefix=f"{GLOBAL_PREFIX}/user", tags=["用户"])
    app.include_router(project_router, prefix=f"{GLOBAL_PREFIX}/project", tags=["项目"])
    app.include_router(file_router, prefix=f"{GLOBAL_PREFIX}/file", tags=["文件"])
