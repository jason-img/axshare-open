import os
import shutil

import config
from Apps.user.models import UserModel
from Utils.utils import move_dir_to_parent
from config import UPLOAD_DIR, STATIC_DIR, SYS_TYPE


def rebase_temp_file(project_code: str, version_code: str, lock_code: int) -> None:
    """
    将主分支变基到指定分支（即从lock_code 目录移到版本根目录）
    :param project_code: 项目code
    :param version_code: 版本Code
    :param lock_code: 锁定号
    :return:
    """
    # 先删除根目录的旧版文件
    items = ['data', 'files', 'images']
    version_root = os.path.join(UPLOAD_DIR, project_code, version_code)
    for dp, dn, filenames in os.walk(version_root):
        if dp == version_root:
            items += filenames
        else:
            break

    for item in items:
        shutil.rmtree(os.path.join(UPLOAD_DIR, project_code, version_code, item), ignore_errors=True)

    # 将最新分支移动到根目录
    move_dir_to_parent(os.path.join(UPLOAD_DIR, project_code, version_code, str(lock_code)))


def delete_temp_file(project_code: str, version_code: str, lock_code: int) -> None:
    """
    删除指定分支
    :param project_code: 项目Code
    :param version_code: 版本Code
    :param lock_code: 锁定号
    :return:
    """
    shutil.rmtree(os.path.join(UPLOAD_DIR, project_code, version_code, str(lock_code)))


def clean_old_temp_file(project_code: str, version_code: str | None = None) -> None:
    """
    TODO 清理过期分支
    :param project_code: 项目Code
    :param version_code: 版本Code，为空则清理整个项目的过期分支
    :return:
    """
    pass


def link_axure_base_file(project_code: str, version_code: str, axure_version: int) -> None:
    """
    将对应版本的Axure plugins、resources 目录链接到项目
    :param project_code: 项目Code
    :param version_code: 版本Code
    :param axure_version: Axure 版本
    :return:
    """
    dirs = ['plugins', 'resources']

    for d in dirs:
        src = os.path.join(STATIC_DIR, f'AxureRP{axure_version}', d)
        dst = os.path.join(UPLOAD_DIR, project_code, version_code, d)
        if not os.path.exists(dst):
            if SYS_TYPE == 'Windows':
                # Windows不支持软链接，复制文件
                shutil.copytree(src, dst)
            else:
                # 创建软链接
                os.symlink(src, dst)
