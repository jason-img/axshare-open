from copy import deepcopy

from fastapi import (
    APIRouter,
    File,
    Form,
    UploadFile,
    Depends,
    BackgroundTasks
)
from Apps.user.models import UserModel
from Apps.user.services import get_current_active_user
from .services import save_files

router = APIRouter()


@router.post("/upload", response_model=dict)
async def upload_file(
        *,
        project_id: str = Form(description='项目ID'),
        branch: str = Form(description='文档版本分支'),
        files: list[UploadFile] = File(description="项目文件"),
        current_user: UserModel = Depends(get_current_active_user),
        background_tasks: BackgroundTasks
):
    background_tasks.add_task(save_files, project_id, branch, deepcopy(files))

    return {'msg': 'ok', 'branch': branch}
