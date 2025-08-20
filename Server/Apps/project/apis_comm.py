from fastapi import HTTPException, status

from config import IS_DEBUG
from .models import ProjectModel, VersionModel
from Apps.user.models import UserModel


async def get_project_by_id(current_user: UserModel, project_id: int) -> ProjectModel:
    if IS_DEBUG: print('get_project_by_id ->')

    project_obj = await ProjectModel.get(id=project_id)
    if project_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif current_user.uid == project_obj.owner_id or str(current_user.uid) in project_obj.teamwork_ids.split(','):
        return project_obj
    else:
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')




async def get_project_by_code(current_user: UserModel, project_code: str) -> ProjectModel:
    if IS_DEBUG: print('get_project_by_code ->')

    project_obj = await ProjectModel.get(code=project_code)
    if project_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif current_user.uid == project_obj.owner_id or str(current_user.uid) in project_obj.teamwork_ids.split(','):
        return project_obj
    else:
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')


async def get_version_by_code(current_user: UserModel, project_code: str, version_code: str):
    if IS_DEBUG: print('get_version_by_code ->')

    version_obj = await VersionModel.get(project_code=project_code, code=version_code)
    if version_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif current_user.uid == version_obj.owner_id or str(current_user.uid) in version_obj.teamwork_ids.split(','):
        return version_obj
    else:
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')


async def get_version_and_check_lock(current_user: UserModel, project_code: str, version_code: str, lock_code: int):
    if IS_DEBUG: print('get_version_and_check_lock ->')

    version_obj = await get_version_by_code(current_user, project_code, version_code)
    # 检查锁
    if version_obj.lock_code != lock_code or version_obj.lock_owner != current_user.uid:
        raise HTTPException(status.HTTP_403_FORBIDDEN, f'获取锁失败，你的锁：{lock_code}，当前锁：{version_obj.lock_code}')

    return version_obj


async def release_lock(current_user: UserModel, project_code: str, version_code: str, lock_code: int):
    # TODO 锁改到redis
    if IS_DEBUG: print('release_lock ->')

    version_obj = await VersionModel.get(project_code=project_code, code=version_code)
    if IS_DEBUG:
        print('version_obj.lock_code ->', version_obj.lock_code)
        print('version_obj.lock_owner ->', version_obj.lock_owner)
    if version_obj is None:
        err_msg = '项目版本不存在'
        print(err_msg)
        raise HTTPException(status.HTTP_404_NOT_FOUND, err_msg)
    if version_obj.lock_code == lock_code:
        version_obj.lock_code = 0
        version_obj.lock_owner = 0
        version_obj.modified_by = current_user.uid
        await version_obj.save()
        if IS_DEBUG:
            print('version_obj.lock_code ->', version_obj.lock_code)
            print('version_obj.lock_owner ->', version_obj.lock_owner)
    elif version_obj.lock_code == 0:
        print('无需释放锁')
    else:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            f'释放锁失败，你的锁：{lock_code}，当前锁：{version_obj.lock_code}')
