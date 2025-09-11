from fastapi import HTTPException, status

from Apps.user.enums import RoleEnum
from Apps.user.models import UserModel
from log import log
from .models import ProjectModel, VersionModel


async def get_project(current_user: UserModel, params: dict) -> ProjectModel:
    """
    根据参数获取单个Project
    :param current_user: 当前用户
    :param params: 查询参数
    :return: ProjectModel
    """
    project_obj = await ProjectModel.get(**params)
    if project_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif (current_user.role == RoleEnum.Admin
          or current_user.uid == project_obj.owner_id
          or str(current_user.uid) in project_obj.teamwork_ids.split(',')
    ):
        return project_obj
    else:
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')


async def get_version(current_user: UserModel, params: dict) -> VersionModel:
    """
    根据参数获取单个Version
    :param current_user: 当前用户
    :param params: 查询参数
    :return: VersionModel
    """
    version_obj = await VersionModel.get(**params)
    if version_obj is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无效的项目ID')
    elif (current_user.role == RoleEnum.Admin
          or current_user.uid == version_obj.owner_id
          or str(current_user.uid) in version_obj.teamwork_ids.split(',')
    ):
        return version_obj
    else:
        raise HTTPException(status.HTTP_403_FORBIDDEN, '无权访问该项目')


async def get_version_and_check_lock(current_user: UserModel, project_code: str, version_code: str,
                                     lock_code: int) -> VersionModel:
    """
    获取版本，并且检查同步锁是否匹配
    :param current_user: 当前用户
    :param project_code: 项目Code
    :param version_code: 版本Code
    :param lock_code: 同步锁Code
    :return: VersionModel
    """
    version_obj = await get_version(current_user,
                                    {'project_code': project_code, 'code': version_code, 'deleted': False})
    # 检查锁
    if version_obj.lock_code != lock_code or version_obj.lock_owner != current_user.uid:
        raise HTTPException(status.HTTP_403_FORBIDDEN, f'获取锁失败，你的锁：{lock_code}，当前锁：{version_obj.lock_code}')

    return version_obj


async def release_lock(current_user: UserModel, project_code: str, version_code: str, lock_code: int) -> None:
    """
    释放锁
    :param current_user: 当前用户
    :param project_code: 项目Code
    :param version_code: 版本Code
    :param lock_code: 同步锁Code
    :return: None
    """
    # TODO 锁改到redis
    log.error('TODO release_lock...')

    version_obj = await VersionModel.get(project_code=project_code, code=version_code, deleted=False)
    log.debug(f'version_obj.lock_code -> {version_obj.lock_code}')
    log.debug(f'version_obj.lock_owner -> {version_obj.lock_owner}')
    if version_obj is None:
        err_msg = '项目版本不存在'
        log.debug(err_msg)
        raise HTTPException(status.HTTP_404_NOT_FOUND, err_msg)
    if version_obj.lock_code == lock_code:
        version_obj.lock_code = 0
        version_obj.lock_owner = 0
        version_obj.modified_by = current_user.uid
        await version_obj.save()
        log.debug('version_obj.lock_code ->', version_obj.lock_code)
        log.debug('version_obj.lock_owner ->', version_obj.lock_owner)
    elif version_obj.lock_code == 0:
        log.debug('无需释放锁')
    else:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            f'释放锁失败，你的锁：{lock_code}，当前锁：{version_obj.lock_code}')
