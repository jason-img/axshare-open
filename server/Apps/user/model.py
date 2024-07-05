from pydantic import BaseModel


class User(BaseModel):
    uid: int
    username: str
    fullname: str | None
    password: str | None
    disabled: bool


class UserInDB(User):
    hashed_password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None
