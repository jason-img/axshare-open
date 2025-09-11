import os
from copy import deepcopy
from datetime import datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    Form,
    UploadFile,
    File,
    HTTPException,
    Depends,
    status,
    BackgroundTasks
)

from config import UPLOAD_DIR, STATIC_INJECT_TYPE
from log import log
from Apps.schemas import ResponseSchema
from Apps.user.models import UserModel
from Apps.user.services import get_current_active_user
from .apis_comm import get_version, get_version_and_check_lock, release_lock
from .services import link_axure_statics, rebase_temp_file, inject_html_file, delete_temp_file, \
    update_project_sync_date, save_sync_files

router = APIRouter()


@router.post('/get_start', response_model=ResponseSchema, description='开始同步项目文件')
async def sync_start(
        *,
        project_code: str = Body(),
        version_code: Annotated[str, Body()] = '0',
        axure_version: int = Body(),
        force_sync: Annotated[bool, Body()] = False,
        current_user: UserModel = Depends(get_current_active_user)
):
    version_obj = await get_version(current_user,
                                    {'project_code': project_code, 'code': version_code, 'deleted': False})
    if version_obj.disabled:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, '版本已停用，无法同步！')

    if version_obj.lock_code != 0 and not force_sync:
        raise HTTPException(status.HTTP_423_LOCKED, '其它用户正在同步中，请稍后再试！')

    if version_obj.axure_version != axure_version:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            f'本次同步Axure版本{axure_version}，与项目Axure版本={version_obj.axure_version}不匹配')

    version_obj.axure_version = axure_version
    lock_code = int(datetime.now().timestamp())
    # 加锁
    version_obj.lock_code = lock_code
    version_obj.lock_owner = current_user.uid
    version_obj.modified_by = current_user.uid
    await version_obj.save()

    return ResponseSchema(data={'project_code': project_code, 'version_code': version_code, 'lock_code': lock_code})


@router.post("/upload", response_model=ResponseSchema)
async def sync_upload(
        *,
        project_code: str = Body(),
        version_code: Annotated[str, Body(description='版本ID')] = '0',
        lock_code: int = Form(description='锁code'),
        files: list[UploadFile] = File(description="项目文件"),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    # TODO 锁放到redis
    await get_version_and_check_lock(current_user, project_code, version_code, lock_code)

    # 异步保存文件
    background_tasks.add_task(save_sync_files, deepcopy(files), project_code, version_code, lock_code)

    return ResponseSchema(data={'project_code': project_code, 'version_code': version_code, 'lock_code': lock_code})


@router.post('/success', response_model=ResponseSchema, description='项目文件同步成功')
async def sync_success(
        *,
        project_code: str = Body(),
        version_code: Annotated[str, Body()] = '0',
        axure_version: int = Body(),
        lock_code: int = Body(),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    # 检查锁
    version_obj = await get_version_and_check_lock(current_user, project_code, version_code, lock_code)

    version_obj.axure_version = axure_version

    version_obj.static_inject_type = STATIC_INJECT_TYPE

    # 从lock_code 目录移到版本根目录
    # background_tasks.add_task(rebase_temp_file, deepcopy(version_obj), lock_code)
    rebase_temp_file(version_obj, lock_code)

    if version_obj.static_inject_type == 'INJECT':
        # 注入js、css，修改plugins、resources 链接
        # background_tasks.add_task(inject_html_file,
        #                           os.path.join(UPLOAD_DIR, version_obj.project_code, version_obj.code),
        #                           version_obj.name,
        #                           version_obj.axure_version)
        inject_html_file(os.path.join(UPLOAD_DIR, version_obj.project_code, version_obj.code),
                         version_obj.name,
                         version_obj.axure_version)
    elif version_obj.static_inject_type == 'STATIC':
        # 将对应版本的Axure plugins、resources 目录链接到项目
        # background_tasks.add_task(link_axure_statics, deepcopy(version_obj))
        link_axure_statics(version_obj)

    # 释放锁
    version_obj.last_sync_lock_code = version_obj.lock_code
    version_obj.lock_code = 0
    version_obj.lock_owner = 0

    version_obj.modified_by = current_user.uid
    await version_obj.save()

    # 更新项目的同步时间
    background_tasks.add_task(update_project_sync_date, current_user, project_code)

    return ResponseSchema(data={'project_code': project_code, 'version_code': version_code, 'lock_code': lock_code})


@router.post("/rollback", response_model=ResponseSchema, description='同步失败，回退项目版本分支')
async def sync_rollback(
        *,
        project_code: str = Body(),
        version_code: Annotated[str, Body()] = '0',
        lock_code: int = Body(),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    # 检查锁
    await get_version_and_check_lock(current_user, project_code, version_code, lock_code)

    # 清理文件
    background_tasks.add_task(delete_temp_file, project_code, version_code, lock_code)

    # 释放锁
    background_tasks.add_task(release_lock, current_user, project_code, version_code, lock_code)

    return ResponseSchema(data={'project_code': project_code, 'version_code': version_code, 'lock_code': lock_code})
