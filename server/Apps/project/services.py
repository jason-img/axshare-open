import os

from config import UPLOAD_DIR, STATIC_DIR, SYS_TYPE


def rebase_branch(project_id: str, branch: int) -> None:
    """
    TODO 将主分支变基到指定分支
    :param project_id: 项目ID
    :param branch: 分支号
    :return:
    """
    pass


def delete_branch(project_id: str, branch: int) -> None:
    """
    TODO 删除指定分支
    :param project_id: 项目ID
    :param branch: 分支号
    :return:
    """
    pass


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
                os.makedirs(dst)
                copy_dir(src, dst)
            else:
                # 创建软链接
                os.symlink(src, dst)


def copy_dir(src_path, target_path) -> None:
    """
    递归拷贝目录
    :param src_path: 源目录
    :param target_path: 目标目录
    :return:
    """
    if os.path.isdir(src_path) and os.path.isdir(target_path):
        file_list_src = os.listdir(src_path)
        for file in file_list_src:
            path = os.path.join(os.path.abspath(src_path), file)
            if os.path.isdir(path):
                path1 = os.path.join(os.path.abspath(target_path), file)
                if not os.path.exists(path1):
                    os.mkdir(path1)
                copy_dir(path, path1)
            else:
                with open(path, 'rb') as read_stream:
                    contents = read_stream.read()
                    path1 = os.path.join(target_path, file)
                    with open(path1, 'wb') as write_stream:
                        write_stream.write(contents)
