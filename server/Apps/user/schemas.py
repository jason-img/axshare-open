from pydantic import BaseModel


class UserSchema(BaseModel):
    uid: int
    username: str
    fullname: str | None
    password: str | None
    disabled: bool


class UserSchemaInDB(UserSchema):
    hashed_password: str


class TokenSchema(BaseModel):
    access_token: str
    token_type: str


class TokenDataSchema(BaseModel):
    username: str | None = None
