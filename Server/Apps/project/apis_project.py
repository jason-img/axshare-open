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
from .schemas import GetProjectRes, EditProjectReq, CreateProjectReq, DeleteProjectReq
from .services import physical_remove_dir, rename_dir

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
        disabled=req_data.disabled,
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

    # 过滤掉前段未传的、为None的字段，以及ID
    data_dict = data.model_dump(exclude_unset=True, exclude_none=True, exclude={'id'})
    log.warning(f'project_edit -> {data_dict}')

    if data.code is not None and data.code != project_obj.code:
        if await ProjectModel.exists(code=data.code):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail='项目编码已存在')
        else:
            background_tasks.add_task(rename_dir,
                                      os.path.join(config.UPLOAD_DIR, project_obj.code),
                                      os.path.join(config.UPLOAD_DIR, data.code))

    # 更新modified 信息
    project_obj.modified_by = current_user.uid
    project_obj.modified_at = datetime.now()

    await project_obj.update_from_dict(data_dict).save()

    # TODO
    # 1. 启用、停用：
    #   - 目录更名？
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
    background_tasks.add_task(physical_remove_dir, os.path.join(config.UPLOAD_DIR, project_obj.code))
    log.warning(f'删除项目 -> {project_obj.to_dict()}')
    await project_obj.delete()
    return ResponseSchema(message='删除成功')
