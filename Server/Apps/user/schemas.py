from pydantic import BaseModel
from datetime import datetime


class UserBaseSchema(BaseModel):
    uid: int
    username: str
    fullname: str | None
    avatar: str | None
    disabled: bool | None = None
    deleted: bool | None = None
    role: str
    disabled: bool | None
    last_login_at: datetime | None = None
    modified_at: datetime | None = None
    created_at: datetime | None = None


class UserSchema(UserBaseSchema):
    password: str | None


class UserSchemaInDB(UserBaseSchema):
    hashed_password: str


class TokenSchema(BaseModel):
    access_token: str
    token_type: str


class TokenDataSchema(BaseModel):
    username: str | None = None
