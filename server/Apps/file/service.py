import os
from fastapi import UploadFile
from config import UPLOAD_DIR, STATIC_DIR, SYS_TYPE
from Utils.utils import create_path


async def save_files(project_id: str, files: list[UploadFile]):
    for file in files:
        filepath = os.path.join(UPLOAD_DIR, project_id, file.filename)
        if '/' in file.filename:
            create_path('/'.join(filepath.split('/')[:-1]))
        with open(filepath, mode="wb+") as file_buffer:
            file_data = await file.read()
            file_buffer.write(file_data)
            print('保存 ->', filepath)


def link_axure_base_file(project_id: str, axure_version: int):
    print(f'TODO: link_axure_base_file -> {project_id} RP{axure_version}')
    dirs = ['plugins', 'resources']

    for d in dirs:
        src = os.path.join(STATIC_DIR, f'AxureRP{axure_version}', d)
        dst = os.path.join(UPLOAD_DIR, project_id, d)
        if SYS_TYPE == 'Windows':
            # Windows不支持软链接，复制文件
            if not os.path.exists(dst):
                os.makedirs(dst)
                copy_dir(src, dst)
        else:
            # 创建软链接
            os.symlink(src, dst)


def copy_dir(src_path, target_path):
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
        return True

    else:
        return False
