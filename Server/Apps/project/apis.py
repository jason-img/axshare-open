from typing import Annotated
from copy import deepcopy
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
from .services import save_files, link_axure_base_file, rebase_branch, delete_branch

router = APIRouter()


@router.post("/sync/upload", response_model=dict)
def sync_upload(
        *,
        project_id: str = Form(description='项目ID'),
        branch: str = Form(description='文档版本分支'),
        files: list[UploadFile] = File(description="项目文件"),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    background_tasks.add_task(save_files, project_id, branch, deepcopy(files))

    return {'msg': 'ok', 'branch': branch}


@router.post('/sync/success', response_model=dict, description='项目版本分支同步成功')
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
    project.current_branch = branch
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
        modified_by=current_user.uid,
        created_by=current_user.uid,
        axure_version=axure_version,
    )

    return project_obj


@router.post("/delete", response_model=dict, description='删除项目')
def project_delete(
        project_id: str = Body(),
        current_user: UserModel = Depends(get_current_active_user)
):
    # TODO
    return {"project_id": project_id}
