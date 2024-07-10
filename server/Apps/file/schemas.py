from pydantic import Field, BaseModel


class UploadFileReq(BaseModel):
    project_id: str = Field(None, title='项目ID')
    axure_version: int | None = Field(None, title='Axure版本号')
    branch: int = Field(None, title='版本分支号')
    is_images: bool = Field(False, title='是否为页面图片')
    files: list = Field(None, title='图片列表')
