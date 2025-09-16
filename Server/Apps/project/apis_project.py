import os.path
import re
from datetime import datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    Query,
    Depends,
    status,
    HTTPException,
    BackgroundTasks
)

import config
from log import log
from Apps.user.models import UserModel
from Apps.user.enums import RoleEnum
from Apps.schemas import ResponseSchema
from Apps.user.services import get_current_active_user
from Utils.utils import random_str
from .apis_comm import get_project
from .enums import ShareStatus
from .models import ProjectModel, VersionModel
from .schemas import GetProjectRes, EditProjectReq, CreateProjectReq
from .services import delete_dir_or_file, rename_dir, create_tar_gz, extract_tar_gz

router = APIRouter()


@router.get("/list", response_model=list[GetProjectRes], description='返回项目列表')
async def project_list(
        query: str | None = None,
        disabled: bool | None = None,
        shared: ShareStatus | None = None,
        uid: int | None = None,
        page_number: int = 1,
        page_size: int = 30,
        current_user: UserModel = Depends(get_current_active_user)
):
    if current_user.role != RoleEnum.Admin or uid is None:
        uid = current_user.uid

    name_query = f"\n  and name regexp '{query}'" if query else ""
    disabled_query = f'\n  and disabled = {disabled}' if disabled is not None else ''
    shared_query = f"\n  and shared = {shared}" if shared is not None else ''

    sql = f"""select * from projects 
where deleted = False
  and (owner_id = {uid} or teamwork_ids regexp '^{uid},|,{uid},|,{uid}$'){name_query}{disabled_query}{shared_query}
order by last_sync_at desc limit {page_number - 1}, {page_size};"""

    return await ProjectModel.raw(sql)


@router.get("/detail", response_model=GetProjectRes, description='项目详情')
async def project_detail(
        code: str,
        current_user: UserModel = Depends(get_current_active_user)
):
    return await get_project(current_user, {'code': code, 'deleted': False})


@router.post("/create", response_model=GetProjectRes, status_code=status.HTTP_201_CREATED, description='创建项目')
async def project_create(
        req_data: Annotated[CreateProjectReq, Body()],
        current_user: UserModel = Depends(get_current_active_user)
):
    log.warning(f'project_create -> req_date = {req_data}')

    if req_data.code is not None and req_data.code != '':
        code = req_data.code
        if not re.match("^[A-Za-z0-9]{" + str(config.CODE_LENGTH) + "}$", code):
            log.info(f'项目编码不符合规范 -> {code}')
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                detail=f'项目编码必须为{config.CODE_LENGTH}位字母或数字')
        else:
            if await ProjectModel.exists(code=code):
                raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                    detail='项目编码已存在！请重新输入，或不输入 由系统自动分配')
    else:
        code = random_str(4)
        while await ProjectModel.exists(code=code):
            code = random_str(4)

    project_obj = await ProjectModel.create(
        code=code,
        name=req_data.name,
        teamwork_ids=req_data.teamwork_ids,
        teamwork_names=req_data.teamwork_names,
        shared=req_data.shared,
        share_pwd=req_data.share_pwd,
        disabled=req_data.disabled if req_data.disabled is not None else False,
        deleted=False,
        owner_id=current_user.uid,
        owner_name=current_user.username,
        modified_by=current_user.uid,
        created_by=current_user.uid,
    )

    # 创建默认版本
    await VersionModel.create(
        code='0',
        name='主干',
        project_code=project_obj.code,
        owner_id=project_obj.owner_id,
        owner_name=project_obj.owner_name,
        teamwork_ids=project_obj.teamwork_ids,  # 默认当前项目的teamwork_ids
        teamwork_names=project_obj.teamwork_names,
        shared=project_obj.shared,
        share_pwd=project_obj.share_pwd,
        axure_version=None,
        static_inject_type=config.STATIC_INJECT_TYPE,
        disabled=project_obj.disabled,
        deleted=False,
        modified_by=project_obj.modified_by,
        created_by=project_obj.created_by,
    )

    return project_obj


@router.post("/edit", response_model=GetProjectRes, description='TODO 编辑项目')
async def project_edit(
        *,
        data: Annotated[EditProjectReq, Body()],
        # ua: Annotated[str | None, Header()] = None,
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    log.warning(f'project_edit -> {data}')
    project_obj = await get_project(current_user, {'id': data.id, 'deleted': False})

    # 非密码分享，清空密码
    data.share_pwd = data.share_pwd if data.shared == ShareStatus.PrivateShared else ''

    # 过滤掉前端未传的、为None的字段，以及ID
    data_dict = data.model_dump(exclude_unset=True, exclude_none=True, exclude={'id'})
    log.warning(f'project_edit -> {data_dict}')

    # 修改Code
    if data.code is not None and data.code != project_obj.code:
        if await ProjectModel.exists(code=data.code):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail='项目编码已存在')
        else:
            project_root = os.path.join(config.UPLOAD_DIR, project_obj.code)
            background_tasks.add_task(rename_dir,
                                      project_root,
                                      os.path.join(config.UPLOAD_DIR, data.code))

            # 修改VersionModel.project_code
            await VersionModel.filter(project_code=project_obj.code).update(project_code=data.code)

            # 先更新Code，以免后面的代码取到旧的
            # TODO 修改Code 同时停用的话，如何保证前一个任务执行完再执行后一个任务？
            #   停用状态下修改Code，恢复时如何处理？
            project_obj.code = data.code

    # 修改状态（备份 or 还原主目录）
    if data.disabled is not None and data.disabled != project_obj.disabled:
        # 停用，将项目目录压缩备份
        if data.disabled:
            backup_filename = f'{datetime.now().strftime('%Y-%m-%d')}.{project_obj.code}.tar.gz'
            backup_path = os.path.join(config.DISABLED_BACKUP_DIR, backup_filename)
            project_root = os.path.join(config.UPLOAD_DIR, project_obj.code)

            background_tasks.add_task(create_tar_gz, project_root, backup_path)
            # 记录备份文件名
            project_obj.backup_file = backup_filename
        # 启用，从备份中恢复项目目录
        else:
            if project_obj.backup_file is not None:
                backup_filename = project_obj.backup_file
                if backup_filename.split('.')[1] == project_obj.code:
                    backup_path = os.path.join(config.DISABLED_BACKUP_DIR, backup_filename)

                    background_tasks.add_task(extract_tar_gz, backup_path, config.UPLOAD_DIR)

                    # 清除备份文件名
                    project_obj.backup_file = None
                else:
                    log.error('项目Code 已改变，无法恢复！')

    # 更新modified 信息
    project_obj.modified_by = current_user.uid
    project_obj.modified_at = datetime.now()

    await project_obj.update_from_dict(data_dict).save()

    # TODO
    # 1. 启用、停用：
    #   - 目录更名？✅
    #   - 超过一定时间后清理文件？
    # 2. 修改所有者
    # 3. 修改团队成员

    return project_obj


@router.post('/delete', response_model=ResponseSchema, description='删除项目')
async def project_delete(
        *,
        code: str = Query(),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    if await VersionModel.exists(project_code=code):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, '项目中有版本，禁止删除！')

    project_obj = await get_project(current_user, {'code': code})
    background_tasks.add_task(delete_dir_or_file, os.path.join(config.UPLOAD_DIR, project_obj.code))
    log.warning(f'删除项目 -> {project_obj.to_dict()}')
    await project_obj.delete()
    return ResponseSchema(message='删除成功')
