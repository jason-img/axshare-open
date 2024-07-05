from os import path
from fastapi import UploadFile
from config import UPLOAD_DIR
from Utils.utils import create_path


async def save_files(project_id: str, files: list[UploadFile]):
    for file in files:
        filepath = path.join(UPLOAD_DIR, project_id, file.filename)
        if '/' in file.filename:
            create_path('/'.join(filepath.split('/')[:-1]))
        with open(filepath, mode="wb+") as file_buffer:
            file_data = await file.read()
            file_buffer.write(file_data)
            print('保存 ->', filepath)


def link_axure_base_file(project_id: str, axure_version: int):
    print(f'TODO: link_axure_base_file -> {project_id} RP{axure_version}')
