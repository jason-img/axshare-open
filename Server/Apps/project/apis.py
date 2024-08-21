import os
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
    Header,
    BackgroundTasks
)

from Utils.utils import random_str
from Apps.user.models import UserModel
from Apps.user.services import get_current_active_user
from .models import ProjectModel
from .schemas import GetProjectRes
from .services import link_axure_base_file, rebase_branch, delete_branch

from config import UPLOAD_DIR

router = APIRouter()


@router.post('/sync/get_start', response_model=dict, description='开始同步项目文件')
async def sync_start(
        *,
        project_id: str = Body(),
        axure_version: int = Body(),
        current_user: UserModel = Depends(get_current_active_user)
):
    project = await ProjectModel.get(disabled=False, pid=project_id)
    if not project:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无此项目')

    if project.axure_version is not None and project.axure_version != axure_version:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            f'本次同步Axure版本{axure_version}，与项目Axure版本={project.axure_version}不匹配')

    print(project.teamwork_ids, type(project.teamwork_ids))

    if current_user.uid == project.owner_id or str(current_user.uid) in project.teamwork_ids.split(','):
        project.axure_version = axure_version
        branch = int(datetime.now().timestamp())
        project.branch = branch
        project.branch_owner = current_user.uid
        project.modified_by = current_user.uid
        await project.save()
    else:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, '无权访问该资源')

    return {'project_id': project_id, 'branch': branch, 'user_id': current_user.uid}


@router.post("/sync/upload", response_model=dict)
async def sync_upload(
        *,
        project_id: str = Form(description='项目ID'),
        branch: int = Form(description='文档版本分支'),
        files: list[UploadFile] = File(description="项目文件"),
        current_user: UserModel = Depends(get_current_active_user)
):
    project = await ProjectModel.get(disabled=False, pid=project_id)
    if not project:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无此项目')

    if project.branch != branch or project.branch_owner != current_user.uid:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, '无权访问该资源')

    for file in files:
        filepath = os.path.join(UPLOAD_DIR, project_id, str(branch), file.filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, mode="wb+") as file_buffer:
            file_data = await file.read()
            file_buffer.write(file_data)

    return {'msg': 'ok', 'branch': branch}


@router.post('/sync/success', response_model=dict, description='项目文件同步成功')
async def sync_success(
        *,
        project_id: str = Body(),
        axure_version: int = Body(),
        branch: int = Body(),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    background_tasks.add_task(link_axure_base_file, project_id, axure_version)
    background_tasks.add_task(rebase_branch, project_id, branch)

    project = await ProjectModel.get(pid=project_id)
    project.axure_version = axure_version
    project.branch = branch
    project.branch_owner = current_user.uid
    project.modified_by = current_user.uid
    await project.save()

    return {'project_id': project_id, 'axure_version': axure_version, 'branch': branch}


@router.post("/sync/rollback", response_model=dict, description='同步失败，回退项目版本分支')
def sync_rollback(
        *,
        project_id: str = Body(),
        branch: int = Body(),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    background_tasks.add_task(delete_branch, project_id, branch)
    return {"project_id": project_id, "branch": branch}


@router.post("/create", response_model=GetProjectRes, status_code=status.HTTP_201_CREATED, description='创建项目')
async def project_create(
        name: str = Body(),
        axure_version: Annotated[int | None, Body()] = None,
        current_user: UserModel = Depends(get_current_active_user)
):
    pid = random_str(4)
    while await ProjectModel.exists(pid=pid):
        pid = random_str(4)

    project_obj = await ProjectModel.create(
        pid=pid,
        name=name,
        owner_id=current_user.uid,
        branch_owner=current_user.uid,
        modified_by=current_user.uid,
        created_by=current_user.uid,
        axure_version=axure_version,
    )

    return project_obj


@router.get("/list", response_model=list[GetProjectRes], description='返回项目列表')
async def project_list(
        query: str | None = None,
        current_user: UserModel = Depends(get_current_active_user)
):
    if query:
        return await ProjectModel.filter(
            owner_id=current_user.uid,
            disabled=False,
            name__icontains=query
        ).all().order_by('-modified_at')
    else:
        return await ProjectModel.filter(owner_id=current_user.uid, disabled=False).all().order_by('-modified_at')


@router.get("/detail", response_model=GetProjectRes, description='返回项目详情')
async def project_detail(
        pid: str,
        current_user: UserModel = Depends(get_current_active_user)
):
    project = await ProjectModel.get(owner_id=current_user.uid, disabled=False, pid=pid)
    if not project:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无此项目')
    return project


@router.post("/update", response_model=dict, description='TODO 更新项目')
def project_update(
        pid: str = Body(),
        ua: Annotated[str | None, Header()] = None,
        current_user: UserModel = Depends(get_current_active_user)
):
    # TODO
    pass


@router.post("/delete", response_model=dict, description='删除项目')
def project_delete(
        project_id: str = Body(),
        current_user: UserModel = Depends(get_current_active_user)
):
    # TODO
    return {"project_id": project_id}
