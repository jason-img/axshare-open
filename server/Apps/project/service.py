import os

from config import UPLOAD_DIR, STATIC_DIR, SYS_TYPE


def link_axure_base_file(project_id: str, branch: int, axure_version: int):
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

    # TODO 移动branch目录下的全部文件、目录到项目根目录


def copy_dir(src_path, target_path):
    """
    递归拷贝目录
    """
    if os.path.isdir(src_path) and os.path.isdir(target_path):
        filelist_src = os.listdir(src_path)
        for file in filelist_src:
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
