from pydantic import BaseModel
from .enums import ShareStatus


class GetProjectRes(BaseModel):
    pid: str
    name: str
    owner_id: int
    axure_version: int | None
    shared: ShareStatus = 0
    share_code: str | None
    current_branch: int | None
