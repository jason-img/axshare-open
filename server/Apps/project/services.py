import os
import shutil
from fastapi import UploadFile

from config import UPLOAD_DIR, STATIC_DIR, SYS_TYPE
from Utils.utils import move_dir_to_parent, create_path


async def save_files(project_id: str, branch: str, files: list[UploadFile]):
    for file in files:
        filepath = os.path.join(UPLOAD_DIR, project_id, branch, file.filename)
        if SYS_TYPE == 'Windows':
            filepath = filepath.replace('/', '\\')
            create_path('\\'.join(filepath.split('\\')[:-1]))
        else:
            create_path('/'.join(filepath.split('/')[:-1]))
        with open(filepath, mode="wb+") as file_buffer:
            file_data = await file.read()
            file_buffer.write(file_data)


def rebase_branch(project_id: str, branch: int) -> None:
    """
    将主分支变基到指定分支（即从branch 目录移到项目根目录）
    :param project_id: 项目ID
    :param branch: 分支号
    :return:
    """
    # 先删除根目录的旧版文件
    items = ['data', 'files', 'images']
    project_dir = os.path.join(UPLOAD_DIR, project_id)
    for dp, dn, filenames in os.walk(project_dir):
        if dp == project_dir:
            items += filenames
        else:
            break

    for item in items:
        shutil.rmtree(os.path.join(UPLOAD_DIR, project_id, item), ignore_errors=True)

    # 将最新分支移动到根目录
    move_dir_to_parent(os.path.join(UPLOAD_DIR, project_id, str(branch)), False)


def delete_branch(project_id: str, branch: int) -> None:
    """
    删除指定分支
    :param project_id: 项目ID
    :param branch: 分支号
    :return:
    """
    shutil.rmtree(os.path.join(UPLOAD_DIR, project_id, str(branch)))


def clean_old_branch(project_id: str) -> None:
    """
    TODO 清理过期分支
    :param project_id: 项目ID
    :return:
    """
    pass


def link_axure_base_file(project_id: str, axure_version: int) -> None:
    """
    将对应版本的Axure plugins、resources 目录链接到项目
    :param project_id: 项目ID
    :param axure_version: Axure 版本
    :return:
    """
    dirs = ['plugins', 'resources']

    for d in dirs:
        src = os.path.join(STATIC_DIR, f'AxureRP{axure_version}', d)
        dst = os.path.join(UPLOAD_DIR, project_id, d)
        if not os.path.exists(dst):
            if SYS_TYPE == 'Windows':
                # Windows不支持软链接，复制文件
                shutil.copytree(src, dst)
            else:
                # 创建软链接
                os.symlink(src, dst)
