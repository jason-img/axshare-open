from datetime import datetime, timedelta, timezone
from typing import Annotated, Optional

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from tortoise.exceptions import DoesNotExist

import config as cfg
from log import log
from .enums import RoleEnum
from .models import UserModel
from .schemas import TokenDataSchema

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=cfg.AUTH_URL, refreshUrl=cfg.REFRESH_URL)
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl=cfg.AUTH_URL, refreshUrl=cfg.REFRESH_URL, auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    密码验证
    :param plain_password: 明文密码
    :param hashed_password: 密码哈希值
    :return: 密码是否匹配
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(plain_password: str) -> str:
    """
    生成明文密码的哈希值
    :param plain_password: 明文密码
    :return: 密码哈希值
    """
    log.debug(f"plain password: {plain_password}")
    pwd_hash = pwd_context.hash(plain_password)
    log.debug(f"hashed password: {pwd_hash}")
    return pwd_hash


async def get_user_by_username(username: str) -> UserModel:
    """
    根据用户名获取用户Model
    :param username: 用户名
    :return: UserModel
    """
    try:
        user = await UserModel.get(username=username)
    except DoesNotExist:
        log.warning(f"用户不存在 -> {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def authenticate_user(username: str, password: str) -> UserModel:
    """
    用户名、密码鉴权
    :param username: 用户名
    :param password: 登陆密码
    :return: UserModel
    """
    user = await get_user_by_username(username)

    if not user or user.disabled or user.deleted or not verify_password(password, user.hashed_password):
        log.warning(f'登陆校验失败 -> {username}')
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码无效",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    创建Token
    :param data:
    :param expires_delta: token有效期时长
    :return: token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=cfg.ACCESS_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, cfg.SECRET_KEY, algorithm=cfg.ALGORITHM)
    return encoded_jwt


async def get_current_active_user_or_none(token: Optional[str] = Depends(oauth2_scheme_optional)) -> UserModel | None:
    """
    :param token: 用户请求时带的token，没有则返回空
    :return: UserModel
    """
    if not token:
        return

    return await get_current_active_user(token)


async def get_current_active_user(token: Annotated[str, Depends(oauth2_scheme)]) -> UserModel:
    """
    :param token: 用户请求时带的token
    :return: UserModel
    """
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

    user = await get_user_by_username(token_data.username)

    log.debug(f'current user -> {user.uid} {user.username}')
    return user


async def verify_admin(token: Annotated[str, Depends(oauth2_scheme)]) -> UserModel:
    current_active_user = await get_current_active_user(token)
    if current_active_user.role == RoleEnum.Admin:
        return current_active_user
    else:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="您无权进行该操作！")
