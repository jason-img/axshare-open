from fastapi import (
    APIRouter,
    File,
    Form,
    UploadFile
)

router = APIRouter()


@router.post("/upload", response_model=dict)
def upload_file(
        project_id: str = Form(description='项目ID'),
        axure_version: int = Form(description='Axure 版本'),
        branch: str = Form(description='文档版本分支'),
        is_images: bool = Form(default=False, description='是否为多文件上传'),
        files: list[UploadFile] = File(description="项目文件")
):
    print('收到上传文件 ->', [file.filename for file in files])
    return {"form_data": {
        "project_id": project_id,
        "axure_version": axure_version,
        "branch": branch,
        "is_images": is_images,
        "filenames": [file.filename for file in files]
    }}
