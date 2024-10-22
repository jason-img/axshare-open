from fastapi import (
    APIRouter,
    Body,
    HTTPException,
    Depends,
    status
)

from Apps.user.models import UserModel
from Apps.user.services import get_current_active_user
from .models import ProjectModel, VersionModel

router = APIRouter()


@router.get('/list', description='根据项目ID获取版本列表')
async def version_list(
        project_id: str,
        version_code: int | None = None,
        version_name: int | None = None,
        current_user: UserModel = Depends(get_current_active_user),
):
    if version_code is not None and version_name is not None:
        return await VersionModel.filter(
            owner_id=current_user.uid,
            pid=project_id,
            disabled=False,
            code=version_code,
            name__icontains=version_name
        ).all().order_by('-modified_at')
    if version_code is not None:
        return await VersionModel.filter(
            owner_id=current_user.uid,
            pid=project_id,
            disabled=False,
            code=version_code
        ).all().order_by('-modified_at')
    elif version_name is not None:
        return await VersionModel.filter(
            owner_id=current_user.uid,
            pid=project_id,
            disabled=False,
            name__icontains=version_name
        ).all().order_by('-modified_at')
    else:
        return await VersionModel.filter(
            owner_id=current_user.uid,
            pid=project_id,
            disabled=False
        ).all().order_by('-modified_at')


@router.get("/detail", description='版本详情')
async def version_detail(
        project_id: str,
        version_code: str,
        current_user: UserModel = Depends(get_current_active_user)
):
    version = await VersionModel.get(owner_id=current_user.uid, disabled=False, code=version_code, pid=project_id)
    if not version:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '版本不存在')
    return version


@router.post('/create', status_code=status.HTTP_201_CREATED, description='创建项目版本')
async def version_create(
        project_id: str = Body(),
        version_code: str = Body(),
        version_name: str = Body(),
        current_user: UserModel = Depends(get_current_active_user),
):
    project_obj = await ProjectModel.get(owner_id=current_user.uid, pid=project_id, disabled=False)
    if project_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')

    if await VersionModel.exists(pid=project_id, code=version_code, disabled=False):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, '项目编码已存在')

    return await VersionModel.create(
        pid=project_id,
        code=version_code,
        name=version_name,
        owner_id=current_user.uid,
        shared=project_obj.shared,
        teamwork_ids=project_obj.teamwork_ids,
        share_code=project_obj.share_code,
        axure_version=project_obj.axure_version,
        branch_owner=current_user.uid,
        disabled=False,
        modified_by=current_user.uid,
        created_by=current_user.uid,
    )


@router.post('/edit', response_model=dict, description='TODO 编辑项目版本')
async def version_edit(
        project_id: str = Body(),
        version_code: str = Body(),
        current_user: UserModel = Depends(get_current_active_user),
):
    # TODO
    pass
