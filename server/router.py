from fastapi import FastAPI

from Apps.file.apis import router as file_router
from Apps.project.apis import router as project_router
from Apps.user.apis import router as user_router
from config import IS_DEV, GLOBAL_PREFIX


def add_router(app: FastAPI):
    if IS_DEV:
        from fastapi.staticfiles import StaticFiles
        from config import (
            STATIC_DIR,
            STATIC_PATH,
            UPLOAD_DIR,
            UPLOAD_PATH,
        )

        # 挂载静态文件
        app.mount(STATIC_PATH, StaticFiles(directory=STATIC_DIR), name=STATIC_PATH)
        app.mount(UPLOAD_PATH, StaticFiles(directory=UPLOAD_DIR), name=UPLOAD_PATH)

    app.include_router(user_router, prefix=f"{GLOBAL_PREFIX}/user", tags=["Users"])
    app.include_router(project_router, prefix=f"{GLOBAL_PREFIX}/project", tags=["Projects"])
    app.include_router(file_router, prefix=f"{GLOBAL_PREFIX}/file", tags=["Project Files"])
