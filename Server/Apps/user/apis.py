from datetime import timedelta, datetime
from typing import Annotated

from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    status
)
from fastapi.security import OAuth2PasswordRequestForm

import config
from log import log
from config import ACCESS_TOKEN_EXPIRE_DAYS
from Utils.utils import validate_username, check_password_strength
from Apps.schemas import ResponseSchema
from .models import UserModel, RoleEnum
from .schemas import UserBaseSchema, TokenSchema
from .services import (
    authenticate_user,
    create_access_token,
    get_current_active_user,
    verify_admin,
    get_password_hash
)

router = APIRouter()


@router.post('/login', response_model=TokenSchema, description='用户登录，获取token')
async def user_login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = await authenticate_user(form_data.username, form_data.password)
    access_token_expires = timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    access_token = create_access_token(
        data={'sub': user.username}, expires_delta=access_token_expires
    )

    user.last_login_at = datetime.now()
    await user.save()

    # return ResponseSchema(data=TokenSchema(access_token=access_token, token_type="Bearer").model_dump())
    return TokenSchema(access_token=access_token, token_type="Bearer")


@router.post('/logout', response_model=ResponseSchema, description='用户退出登陆')
async def user_logout(current_user: UserModel = Depends(get_current_active_user)):
    # TODO 清理token
    return ResponseSchema(message=f'User {current_user.username}, logout success!')


@router.post('/token/refresh', response_model=TokenSchema, description='刷新token')
def token_refresh(current_user: UserModel = Depends(get_current_active_user)):
    access_token_expires = timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    access_token = create_access_token(
        data={'sub': current_user.username}, expires_delta=access_token_expires
    )
    return TokenSchema(access_token=access_token, token_type="Bearer")


@router.get("/current", response_model=UserBaseSchema, description='获取当前用户信息')
def get_current_user(current_user: UserModel = Depends(get_current_active_user)):
    return current_user


@router.post('/register', response_model=UserBaseSchema, description='用户注册')
async def user_register(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    # 用户名校验
    is_valid, message = validate_username(form_data.username)
    if not is_valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)

    # 密码校验
    strength_level, message = check_password_strength(form_data.password)
    if strength_level < 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)

    # 用户名查重
    if await UserModel.exists(username=form_data.username):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")

    user = await UserModel.create(
        username=form_data.username,
        hashed_password=get_password_hash(form_data.password),
        avatar=config.DEFAULT_AVATAR,
        role=RoleEnum.User
    )

    try:
        await user.save()
    except Exception as e:
        log.debug(e)
        raise HTTPException(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            '服务器未知异常'
        )

    return user


@router.get('/list', response_model=list[UserBaseSchema], description='用户列表')
async def user_list(
        query: str | None = None,
        disabled: bool | None = None,
        deleted: bool | None = None,
        role: RoleEnum | None = None,
        uid: int | None = None,
        page_number: int = 1,
        page_size: int = 30,
        _=Depends(verify_admin)
):
    name_query = f"\n  and (username regexp '{query}' or fullname regexp '{query}')" if query else ''
    disabled_query = f'\n  and disabled = {disabled}' if disabled is not None else ''
    deleted_query = f'\n  and deleted = {deleted}' if deleted is not None else ''
    role_query = f"\n  and role = '{role.value}'" if role is not None else ''
    uid_query = f"\n  and uid = {uid}" if uid is not None else ''

    sql = f"""select * from users 
    where 1 = 1
      {name_query}{disabled_query}{deleted_query}{role_query}{uid_query}
    order by created_at desc limit {page_number - 1}, {page_size};"""

    return await UserModel.raw(sql)


@router.post('/update', response_model=UserBaseSchema, description='修改用户')
async def user_update(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    # TODO
    pass


@router.post('/avatar/upload', description='上传用户头像')
async def user_avatar_upload():
    # TODO
    pass
