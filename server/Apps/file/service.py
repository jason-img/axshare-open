import os

from fastapi import UploadFile

from Utils.utils import create_path
from config import UPLOAD_DIR


async def save_files(project_id: str, branch: int, files: list[UploadFile]):
    for file in files:
        filepath = os.path.join(UPLOAD_DIR, project_id, str(branch), file.filename)
        if '/' in file.filename:
            create_path('/'.join(filepath.split('/')[:-1]))
        with open(filepath, mode="wb+") as file_buffer:
            file_data = await file.read()
            file_buffer.write(file_data)
