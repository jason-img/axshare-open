import re
from datetime import datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    Depends,
    status,
    HTTPException
)

import config
from log import log
from Apps.user.models import UserModel
from Apps.user.enums import RoleEnum
from Apps.user.services import get_current_active_user
from Utils.utils import random_str
from .apis_comm import get_project
from .models import ProjectModel, VersionModel
from .schemas import GetProjectRes, EditeProjectReq

router = APIRouter()


@router.get("/list", response_model=list[GetProjectRes], description='返回项目列表')
async def project_list(
        query: str | None = None,
        disabled: bool | None = None,
        shared: bool | None = None,
        uid: int | None = None,
        page_number: int = 1,
        page_size: int = 30,
        current_user: UserModel = Depends(get_current_active_user)
):
    if current_user.role != RoleEnum.Admin or uid is None:
        uid = current_user.uid
    name_query = f" and name regexp '{query}'" if query else ""
    disabled_query = ''
    shared_query = ''

    if disabled:
        disabled_query = ' and disabled = True'
    elif disabled is False:
        disabled_query = ' and disabled = False'

    if shared:
        shared_query = f" and shared = 1"
    elif shared is False:
        shared_query = f" and shared = 0"

    query = f"""select * from projects 
where (owner_id = {uid} or teamwork_ids regexp '^{uid},|,{uid},|,{uid}$'){name_query}{disabled_query}{shared_query}
order by last_sync_date desc limit {page_number - 1}, {page_size};"""

    log.debug(query)

    return await ProjectModel.raw(query)


@router.get("/detail", response_model=GetProjectRes, description='项目详情')
async def project_detail(
        code: str,
        current_user: UserModel = Depends(get_current_active_user)
):
    return await get_project(current_user, {'code': code})


@router.post("/create", response_model=GetProjectRes, status_code=status.HTTP_201_CREATED, description='创建项目')
async def project_create(
        name: str = Body(),
        code: Annotated[str | None, Body()] = None,
        axure_version: Annotated[int | None, Body()] = None,
        current_user: UserModel = Depends(get_current_active_user)
):
    if code is not None:
        if not re.match("^[A-Za-z0-9]{" + str(config.CODE_LENGTH) + "}$", code):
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
        name=name,
        # teamwork_ids=f'{current_user.uid}',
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
        # teamwork_ids=f'{project_obj.teamwork_ids}',  # 默认当前项目的teamwork_ids
        # teamwork_names=f'{project_obj.teamwork_names}',
        shared=project_obj.shared,
        share_pwd=project_obj.share_pwd,
        axure_version=axure_version,
        disabled=project_obj.disabled,
        modified_by=project_obj.modified_by,
        created_by=project_obj.created_by,
    )

    return project_obj


@router.post("/edit", response_model=GetProjectRes, description='TODO 编辑项目')
async def project_edit(
        data: Annotated[EditeProjectReq, Body()],
        # ua: Annotated[str | None, Header()] = None,
        current_user: UserModel = Depends(get_current_active_user)
):
    project = await get_project(current_user, {'id': data.id})
    data_dict = data.model_dump(exclude_unset=True, exclude_none=True, exclude={'id'})
    await project.update_from_dict(data_dict)
    project.modified_by = current_user.uid
    project.modified_at = datetime.now()
    await project.save()

    # TODO
    # 修改code 需要更新文件路径
    # 启用、停用：
    #   - 同步停用全部版本；
    #   - 目录更名；
    #   - 超过一定时间后清理文件？

    return project
