from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from tortoise.exceptions import DoesNotExist
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from loguru import logger

from .schemas import UserSchema, UserSchemaInDB, TokenDataSchema
from .models import UserModel
import config as cfg

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=cfg.AUTH_URL)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    密码验证
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(plain_password: str) -> str:
    """
    生成明文密码的哈希值
    """
    return pwd_context.hash(plain_password)


async def get_user(username: str) -> UserModel:
    """
    根据用户名获取用户
    """
    try:
        user = await UserModel.get(username=username)
    except DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def authenticate_user(username: str, password: str) -> UserModel:
    """
    用户名、密码鉴权
    """
    user = await get_user(username)

    if not user or user.disabled or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码无效",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    创建Token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(hours=cfg.ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, cfg.SECRET_KEY, algorithm=cfg.ALGORITHM)
    return encoded_jwt


async def get_current_active_user(token: Annotated[str, Depends(oauth2_scheme)]):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, cfg.SECRET_KEY, algorithms=[cfg.ALGORITHM])
    except InvalidTokenError:
        raise credentials_exception

    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception

    token_data = TokenDataSchema(username=username)

    user = await get_user(token_data.username)

    # print('current user ->', user.username)
    return user
