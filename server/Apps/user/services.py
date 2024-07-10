from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext

from .schemas import UserSchema, UserSchemaInDB, TokenDataSchema
import config as cfg

fake_users_db = {
    "johndoe": {
        "id": 1,
        "username": "johndoe",
        "fullname": "John Doe",
        "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",
        "disabled": False,
    },
    "alice": {
        "id": 2,
        "username": "jason",
        "fullname": "Jason Blue",
        "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",
        "disabled": True,
    },
}

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=cfg.AUTH_URL)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    密码验证
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    生成明文密码的哈希值
    """
    return pwd_context.hash(password)


def get_user(db, username: str) -> UserSchemaInDB:
    """
    根据用户名查询用户
    """
    if username in db:
        user_dict = db[username]
        return UserSchemaInDB(**user_dict)


def authenticate_user(fake_db, username: str, password: str) -> UserSchemaInDB | None:
    """
    用户名、密码鉴权
    """
    user = get_user(fake_db, username)

    if not user:
        raise HTTPException(401, "用户不存在", headers={"WWW-Authenticate": "Bearer"})
    elif user.disabled:
        raise HTTPException(401, "用户已停用", headers={"WWW-Authenticate": "Bearer"})
    elif not verify_password(password, user.hashed_password):
        raise HTTPException(401, "用户名或密码无效", headers={"WWW-Authenticate": "Bearer"})

    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    创建Token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, cfg.SECRET_KEY, algorithm=cfg.ALGORITHM)
    return encoded_jwt


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, cfg.SECRET_KEY, algorithms=[cfg.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenDataSchema(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = get_user(fake_users_db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
        current_user: Annotated[UserSchema, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user
