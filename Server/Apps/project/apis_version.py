import re
from datetime import datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    HTTPException,
    Depends,
    status
)

import config
from log import log
from Apps.user.models import UserModel
from Apps.user.enums import RoleEnum
from Apps.user.services import get_current_active_user
from Utils.utils import random_str
from .apis_comm import get_version
from .models import ProjectModel, VersionModel
from .schemas import GetVersionRes, EditeVersionReq

router = APIRouter()


@router.get('/list', response_model=list[GetVersionRes], description='根据项目ID获取版本列表')
async def version_list(
        project_code: str,
        version_code: str | None = None,
        version_name: str | None = None,
        disabled: bool | None = None,
        shared: bool | None = None,
        uid: int | None = None,
        page_number: int = 1,
        page_size: int = 30,
        current_user: UserModel = Depends(get_current_active_user),
):
    if current_user.role != RoleEnum.Admin or uid is None:
        uid = current_user.uid
    name_query = f" and name regexp '{version_name}'" if version_name else ""
    code_query = f" and code regexp '{version_code}'" if version_code else ""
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

    query = f"""select * from versions
where project_code='{project_code}'
  and (owner_id = {uid} or teamwork_ids regexp '^{uid},|,{uid},|,{uid}$')
 {name_query}{code_query}{disabled_query}{shared_query}
order by modified_at desc limit {page_number - 1}, {page_size};"""

    log.debug(query)

    return await VersionModel.raw(query)


@router.get("/detail", response_model=GetVersionRes, description='版本详情')
async def version_detail(
        project_code: str,
        version_code: str,
        current_user: UserModel = Depends(get_current_active_user)
):
    return await get_version(current_user, {'project_code': project_code, 'code': version_code})


@router.post('/create', response_model=GetVersionRes, status_code=status.HTTP_201_CREATED, description='创建项目版本')
async def version_create(
        project_code: str = Body(),
        axure_version: Annotated[int | None, Body()] = None,
        version_code: Annotated[str | None, Body()] = None,
        version_name: str = Body(),
        current_user: UserModel = Depends(get_current_active_user),
):
    project_obj = await ProjectModel.get(code=project_code, disabled=False)
    if project_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif current_user.uid != project_obj.owner_id and current_user.uid not in project_obj.teamwork_ids.split(','):
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')

    if await VersionModel.exists(project_code=project_code, code=version_code, disabled=False):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, '项目编码已存在')

    if version_code is not None:
        if not re.match("^[A-Za-z0-9]{" + str(config.CODE_LENGTH) + "}$", version_code):
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                detail=f'版本编码必须为{config.CODE_LENGTH}位字母或数字')
        else:
            if await VersionModel.exists(code=version_code):
                raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                    detail='项目编码已存在！请重新输入，或不输入 由系统自动分配')
    else:
        version_code = random_str(4)
        while await VersionModel.exists(code=version_code):
            version_code = random_str(4)

    return await VersionModel.create(
        project_code=project_code,
        code=version_code,
        name=version_name,
        owner_id=current_user.uid,
        owner_name=current_user.username,
        shared=project_obj.shared,
        teamwork_ids=project_obj.teamwork_ids,
        teamwork_names=project_obj.teamwork_names,
        share_pwd=project_obj.share_pwd,
        axure_version=axure_version,
        disabled=False,
        modified_by=current_user.uid,
        created_by=current_user.uid,
    )


@router.post('/edit', response_model=GetVersionRes, description='TODO 编辑项目版本')
async def version_edit(
        data: Annotated[EditeVersionReq, Body()],
        current_user: UserModel = Depends(get_current_active_user),
):
    version_obj = await get_version(current_user, {'project_code': data.project_code, 'code': data.code})

    data_dict = data.model_dump(exclude_unset=True, exclude_none=True, exclude={'id'})
    await version_obj.update_from_dict(data_dict)
    version_obj.modified_by = current_user.uid
    version_obj.modified_at = datetime.now()
    await version_obj.save()

    # TODO
    # 修改code 需要更新文件路径
    # 启用、停用：
    #   - 同步停用全部版本；
    #   - 目录更名；
    #   - 超过一定时间后清理文件？

    return version_obj
