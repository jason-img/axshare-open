from copy import deepcopy
from os import path
from fastapi import (
    APIRouter,
    File,
    Form,
    UploadFile,
    BackgroundTasks
)
from .service import save_files, link_axure_base_file
from config import UPLOAD_DIR
from Utils.utils import create_path

router = APIRouter()


@router.post("/upload", response_model=dict, dependencies=[])
async def upload_file(
        *,
        project_id: str = Form(description='项目ID'),
        axure_version: int = Form(description='Axure 版本'),
        branch: str = Form(description='文档版本分支'),
        is_images: bool = Form(default=False, description='是否为多文件上传'),
        files: list[UploadFile] = File(description="项目文件"),
        background_tasks: BackgroundTasks
):
    background_tasks.add_task(save_files, project_id, deepcopy(files))
    background_tasks.add_task(link_axure_base_file, project_id, axure_version)

    return {"form_data": {
        "project_id": project_id,
        "axure_version": axure_version,
        "branch": branch,
        "is_images": is_images,
        "filenames": [file.filename for file in files]
    }}
