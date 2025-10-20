from fastapi import FastAPI

from Apps.msg_sync.apis import router as msg_sync_router
from Apps.project.apis_project import router as project_router
from Apps.project.apis_sync import router as sync_router
from Apps.project.apis_version import router as version_router
from Apps.user.apis import router as user_router
from config import IS_DEV, GLOBAL_PREFIX


def add_router(app: FastAPI):
    if IS_DEV:
        from fastapi.staticfiles import StaticFiles
        from config import (
            STATIC_DIR,
            STATIC_PATH,
            UPLOAD_DIR,
            SHARE_PATH
        )

        # 挂载静态文件
        app.mount(STATIC_PATH, StaticFiles(directory=STATIC_DIR), name=STATIC_PATH)
        app.mount(SHARE_PATH, StaticFiles(directory=UPLOAD_DIR), name=SHARE_PATH)

    app.include_router(msg_sync_router, prefix=f"{GLOBAL_PREFIX}/msg_sync", tags=["MsgSyncs"])
    app.include_router(project_router, prefix=f"{GLOBAL_PREFIX}/project", tags=["Projects"])
    app.include_router(sync_router, prefix=f"{GLOBAL_PREFIX}/sync", tags=["Project sync"])
    app.include_router(version_router, prefix=f"{GLOBAL_PREFIX}/version", tags=["Project versions"])
    app.include_router(user_router, prefix=f"{GLOBAL_PREFIX}/user", tags=["Users"])
