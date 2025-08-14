from pydantic import BaseModel


class UserBaseSchema(BaseModel):
    uid: int
    username: str
    fullname: str | None
    avatar: str | None
    roles: str
    disabled: bool | None


class UserSchema(UserBaseSchema):
    password: str | None


class UserSchemaInDB(UserBaseSchema):
    hashed_password: str


class TokenSchema(BaseModel):
    access_token: str
    token_type: str


class TokenDataSchema(BaseModel):
    username: str | None = None
