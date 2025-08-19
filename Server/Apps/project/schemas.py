from datetime import datetime
from pydantic import BaseModel
from .enums import ShareStatus


class GetProjectRes(BaseModel):
    id: int
    code: str
    name: str
    owner_id: int
    teamwork_ids: str
    shared: ShareStatus = 0
    share_pwd: str | None
    disabled: bool
    modified_at: datetime
    created_at: datetime


class GetVersionRes(BaseModel):
    id: int
    code: str
    name: str
    project_code: str
    owner_id: int
    teamwork_ids: str
    axure_version: int | None
    shared: ShareStatus = 0
    share_pwd: str | None
    lock_code: int | None
    disabled: bool
    modified_at: datetime
    created_at: datetime
