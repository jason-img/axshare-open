from fastapi import HTTPException, status

from .models import ProjectModel, VersionModel
from Apps.user.models import UserModel


async def get_project_by_code(current_user: UserModel, project_code: str):
    project_obj = await ProjectModel.get(code=project_code)
    if project_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif current_user.uid != project_obj.owner_id or str(current_user.uid) not in project_obj.teamwork_ids.split(','):
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')

    return project_obj


async def get_version_by_code(current_user: UserModel, project_code: str, version_code: str):
    version_obj = await VersionModel.get(project_code=project_code, code=version_code)
    if version_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif current_user.uid != version_obj.owner_id or str(current_user.uid) not in version_obj.teamwork_ids.split(','):
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')

    return version_obj


async def get_version_and_check_lock(current_user: UserModel, project_code: str, version_code: str, lock_code: int):
    version_obj = await get_version_by_code(current_user, project_code, version_code)
    # 检查锁
    if version_obj.lock_code != lock_code or version_obj.lock_owner != current_user.uid:
        raise HTTPException(status.HTTP_403_FORBIDDEN, '获取锁失败')

    return version_obj


async def release_lock(current_user: UserModel, project_code: str, version_code: str):
    # TODO 锁改到redis
    obj = await VersionModel.get(project_code=project_code, code=version_code)
    if obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '项目版本不存在')
    obj.lock_code = None
    obj.lock_owner = None
    obj.modified_by = current_user.uid
    await obj.save()
