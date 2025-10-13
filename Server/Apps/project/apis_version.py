import os
import re
from datetime import datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    HTTPException,
    Depends,
    status, BackgroundTasks
)
from tortoise import Tortoise

import config
from log import log
from Apps.user.models import UserModel
from Apps.user.enums import RoleEnum
from Apps.user.services import get_current_active_user
from Utils.utils import random_str
from .apis_comm import get_version
from .enums import ShareStatus, DeleteVersionActions
from .models import ProjectModel, VersionModel
from .schemas import GetVersionRes, EditeVersionReq
from .services import delete_dir_or_file, link_new_version_axure_statics, rename_dir, create_tar_gz, extract_tar_gz, \
    change_inject_html_file
from ..schemas import ResponseSchema

router = APIRouter()


@router.get('/list', response_model=list[GetVersionRes], description='根据项目ID获取版本列表')
async def version_list(
        *,
        project_code: str,
        version_code: str | None = None,
        query: str | None = None,
        disabled: bool | None = None,
        shared: ShareStatus | None = None,
        uid: int | None = None,
        page_number: int = 1,
        page_size: int = 30,
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    if current_user.role != RoleEnum.Admin or uid is None:
        uid = current_user.uid

    name_query = f"\n  and v.name regexp '{query}'" if query else ""
    code_query = f"\n  and v.code regexp '{version_code}'" if version_code else ""
    disabled_query = f'\n  and v.disabled = {disabled}' if disabled is not None else ''
    shared_query = f"\n  and v.shared = {shared}" if shared is not None else ''

    sql = f"""select v.*, p.name as project_name
from versions v
  join projects p on v.project_code = p.code
where v.deleted = False
  and p.deleted = False
  and v.project_code='{project_code}'
  and (v.owner_id = {uid} or v.teamwork_ids regexp '^{uid},|,{uid},|,{uid}$'){name_query}{code_query}{disabled_query}{shared_query}
order by v.modified_at desc limit {page_number - 1}, {page_size};"""

    conn = Tortoise().get_connection('default')

    result = await conn.execute_query_dict(sql)

    # 关闭数据库连接
    background_tasks.add_task(Tortoise.close_connections)

    return result


@router.get("/detail", response_model=GetVersionRes, description='版本详情')
async def version_detail(
        project_code: str,
        version_code: str,
        current_user: UserModel = Depends(get_current_active_user)
):
    return await get_version(current_user, {'project_code': project_code, 'code': version_code, 'deleted': False})


@router.post('/create', response_model=GetVersionRes, status_code=status.HTTP_201_CREATED, description='创建项目版本')
async def version_create(
        project_code: str = Body(),
        axure_version: Annotated[int | None, Body()] = None,
        code: Annotated[str | None, Body()] = None,
        name: str = Body(),
        current_user: UserModel = Depends(get_current_active_user),
):
    # TODO 改为接收对象参数

    project_obj = await ProjectModel.get(code=project_code, disabled=False)
    if project_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif current_user.uid != project_obj.owner_id and current_user.uid not in project_obj.teamwork_ids.split(','):
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')

    if await VersionModel.exists(project_code=project_code, code=code, disabled=False):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, '项目编码已存在')

    if code is not None:
        if not re.match("^[A-Za-z0-9]{" + str(config.CODE_LENGTH) + "}$", code):
            raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                detail=f'版本编码必须为{config.CODE_LENGTH}位字母或数字')
        else:
            if await VersionModel.exists(code=code):
                raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                    detail='项目编码已存在！请重新输入，或不输入 由系统自动分配')
    else:
        code = random_str(4)
        while await VersionModel.exists(code=code):
            code = random_str(4)

    return await VersionModel.create(
        project_code=project_code,
        code=code,
        name=name,
        owner_id=current_user.uid,
        owner_name=current_user.username,
        shared=project_obj.shared,
        teamwork_ids=project_obj.teamwork_ids,
        teamwork_names=project_obj.teamwork_names,
        share_pwd=project_obj.share_pwd,
        axure_version=axure_version,
        static_inject_type=config.STATIC_INJECT_TYPE,
        disabled=False,
        deleted=False,
        modified_by=current_user.uid,
        created_by=current_user.uid,
    )


@router.post('/edit', response_model=ResponseSchema, description='编辑项目版本')
async def version_edit(
        *,
        data: Annotated[EditeVersionReq, Body()],
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    log.warning(f'version_edit -> {data}')
    version_obj = await get_version(current_user, {'id': data.id, 'deleted': False})

    # 非密码分享，清空密码
    data.share_pwd = data.share_pwd if data.shared == ShareStatus.PrivateShared else ''

    # 过滤掉前段未传的、为None的字段，以及ID
    data_dict = data.model_dump(exclude_unset=True, exclude_none=True, exclude={'id'})
    log.warning(f'version_edit -> {data_dict}')

    # 修改Axure 版本
    if data.axure_version is not None and data.axure_version != version_obj.axure_version:
        # 重新链接axure 静态文件
        background_tasks.add_task(link_new_version_axure_statics, version_obj, data.axure_version)

        # 如果静态文件是注入到HTML的，则修改注入
        if version_obj.static_inject_type == 'INJECT':
            background_tasks.add_task(change_inject_html_file,
                                      os.path.join(config.UPLOAD_DIR, version_obj.project_code, version_obj.code),
                                      version_obj.axure_version, data.axure_version)

    # 修改Code
    if data.code is not None and data.code != version_obj.code:
        if version_obj.code == '0':
            # 主干版本禁止修改Code
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail='主干版本禁止修改Code')
        elif await VersionModel.exists(code=data.code, project_code=version_obj.project_code):
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="版本Code 已存在！")
        else:
            # 修改Version 目录名
            background_tasks.add_task(rename_dir,
                                      os.path.join(config.UPLOAD_DIR, version_obj.project_code, version_obj.code),
                                      os.path.join(config.UPLOAD_DIR, version_obj.project_code, data.code))

            # 先更新Code，以免后面的代码取到旧的
            version_obj.code = data.code

    # 修改状态（备份 or 还原主目录）
    if data.disabled is not None and data.disabled != version_obj.disabled:
        # 停用，将项目目录压缩备份
        if data.disabled:
            log.warning('停用，将项目目录压缩备份')
            backup_filename = f'{datetime.now().strftime('%Y-%m-%d')}.{version_obj.project_code}.{version_obj.code}.tar.gz'
            backup_path = os.path.join(config.DISABLED_BACKUP_DIR, backup_filename)
            version_root = os.path.join(config.UPLOAD_DIR, version_obj.project_code, version_obj.code)

            background_tasks.add_task(create_tar_gz, version_root, backup_path)
            # 记录备份文件名
            version_obj.backup_file = backup_filename
        # 启用，从备份中恢复项目目录
        else:
            log.warning('启用，从备份中恢复项目目录')
            if version_obj.backup_file is not None:
                backup_filename = version_obj.backup_file
                _txt = backup_filename.split('.')
                if len(_txt) == 5:
                    backup_project_code = _txt[1]
                    backup_version_code = _txt[2]
                    if backup_project_code == version_obj.project_code and backup_version_code == version_obj.code:
                        backup_path = os.path.join(config.DISABLED_BACKUP_DIR, backup_filename)

                        background_tasks.add_task(extract_tar_gz, backup_path,
                                                  os.path.join(config.UPLOAD_DIR, version_obj.project_code))

                        # 清除备份文件名
                        version_obj.backup_file = None
                    else:
                        log.error('项目Code 或版本Code 已改变，无法恢复！')
                else:
                    log.error('备份文件名不符合规范，无法恢复！')

    # 更新modified 信息
    version_obj.modified_by = current_user.uid
    version_obj.modified_at = datetime.now()

    await version_obj.update_from_dict(data_dict).save()

    # TODO
    # 1. 启用、停用：
    #   - 目录更名？✅
    #   - 超过一定时间后清理文件？
    # 2. 修改所有者
    # 3. 修改团队成员

    return ResponseSchema(message='更新成功')


@router.post('/delete', response_model=ResponseSchema, description='删除版本')
async def version_delete(
        *,
        version_id: int,
        action: DeleteVersionActions = DeleteVersionActions.deleteVersion,
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    version_obj = await get_version(current_user, {'id': version_id})
    log.warning(f'清除版本HTML文件 -> {version_obj}')
    background_tasks.add_task(delete_dir_or_file,
                              os.path.join(config.UPLOAD_DIR, version_obj.project_code, version_obj.code))

    if action == DeleteVersionActions.deleteVersion:
        log.warning(f'删除版本 -> {version_obj}')
        await version_obj.delete()
    elif action == DeleteVersionActions.cleanHtml:
        version_obj.axure_version = None
        await version_obj.save()
    return ResponseSchema(message='删除成功')
