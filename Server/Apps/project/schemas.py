from datetime import datetime
from pydantic import BaseModel
from .enums import ShareStatus


class GetProjectRes(BaseModel):
    id: int
    code: str
    name: str
    owner_id: int
    owner_name: str
    teamwork_ids: str
    teamwork_names: str | None
    shared: ShareStatus
    share_pwd: str | None
    disabled: bool
    last_sync_at: datetime | None
    modified_at: datetime
    created_at: datetime


class CreateProjectReq(BaseModel):
    code: str | None = None
    name: str
    teamwork_ids: str | None = ''
    teamwork_names: str | None = None
    shared: ShareStatus | None = ShareStatus.PublicShared
    share_pwd: str | None = None
    disabled: bool | None = False


class EditProjectReq(BaseModel):
    id: int
    code: str | None = None
    name: str | None = None
    owner_id: int | None = None
    owner_name: str | None = None
    teamwork_ids: str | None = ''
    teamwork_names: str | None = None
    shared: ShareStatus | None = None
    share_pwd: str | None = None
    disabled: bool | None = None
    # modified_at: datetime | None = None
    # created_at: datetime | None = None


class DeleteProjectReq(BaseModel):
    code: str


class GetVersionRes(BaseModel):
    id: int
    code: str
    name: str
    project_code: str
    project_name: str | None = None
    owner_id: int
    owner_name: str
    teamwork_ids: str
    teamwork_names: str | None
    axure_version: int | None
    shared: ShareStatus = 0
    share_pwd: str | None
    lock_code: int | None
    disabled: bool
    modified_at: datetime
    created_at: datetime


class EditeVersionReq(BaseModel):
    id: int
    # project_code: str
    code: str | None = None
    name: str | None = None
    owner_id: int | None = None
    teamwork_ids: str | None = None
    shared: ShareStatus | None = None
    share_pwd: str | None = None
    axure_version: int | None = None
    lock_code: int | None = None
    disabled: bool | None = None
    # modified_at: datetime | None = None
    # created_at: datetime | None = None
