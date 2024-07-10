from copy import deepcopy

from fastapi import (
    APIRouter,
    File,
    Form,
    UploadFile,
    BackgroundTasks
)

from .services import save_files

router = APIRouter()


@router.post("/upload", response_model=dict, dependencies=[])
async def upload_file(
        *,
        project_id: str = Form(description='项目ID'),
        branch: str = Form(description='文档版本分支'),
        files: list[UploadFile] = File(description="项目文件"),
        background_tasks: BackgroundTasks
):
    background_tasks.add_task(save_files, project_id, branch, deepcopy(files))

    return {'msg': 'ok', 'branch': branch}
