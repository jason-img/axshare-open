from fastapi import (
    APIRouter,
    File,
    Form,
    UploadFile
)

router = APIRouter()


@router.post("/upload", response_model=dict)
def upload_file(
        project_id: int = Form(),
        axure_version: int = Form(),
        branch: str = Form(...),
        is_images: bool = Form(default=False),
        files: list[UploadFile] = File()
):
    print('收到上传文件 ->', [file.filename for file in files])
    return {"form_data": {
        "project_id": project_id,
        "axure_version": axure_version,
        "branch": branch,
        "is_images": is_images,
        "filenames": [file.filename for file in files]
    }}
