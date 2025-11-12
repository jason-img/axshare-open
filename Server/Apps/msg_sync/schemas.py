from datetime import datetime
from pydantic import BaseModel


class GetMsgSyncRes(BaseModel):
    id: int
    user_id: int = 0
    username: str | None = None
    msg: str
    disabled: bool
    modified_at: datetime
    created_at: datetime


class UpdateMsgSyncReq(BaseModel):
    id: int
    msg: str | None = None
    disabled: bool | None = None


class CreateMsgSyncReq(BaseModel):
    msg: str
    disabled: bool = False
