from typing import Annotated

from fastapi import (
    APIRouter,
    Body,
    HTTPException,
    Depends,
    status,
    Header
)

from Apps.user.models import UserModel
from Apps.user.services import get_current_active_user
from Utils.utils import random_str
from .models import ProjectModel, VersionModel
from .schemas import GetProjectRes

router = APIRouter()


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


@router.get("/detail", response_model=GetProjectRes, description='项目详情')
async def project_detail(
        pid: str,
        current_user: UserModel = Depends(get_current_active_user)
):
    project = await ProjectModel.get(owner_id=current_user.uid, disabled=False, pid=pid)
    if not project:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无此项目')
    return project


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

    # 创建默认版本
    await VersionModel.create(
        pid=project_obj.pid,
        owner_id=project_obj.owner_id,
        shared=project_obj.shared,
        teamwork_ids=project_obj.teamwork_ids,
        share_code=project_obj.share_code,
        axure_version=project_obj.axure_version,
        branch=project_obj.branch,
        branch_owner=project_obj.branch_owner,
        disabled=project_obj.disabled,
        modified_by=project_obj.modified_by,
        modified_at=project_obj.modified_at,
        created_by=project_obj.created_by,
        created_at=project_obj.created_at,
    )

    return project_obj


@router.post("/edit", response_model=dict, description='TODO 编辑项目')
def project_update(
        pid: str = Body(),
        ua: Annotated[str | None, Header()] = None,
        current_user: UserModel = Depends(get_current_active_user)
):
    # TODO
    pass
