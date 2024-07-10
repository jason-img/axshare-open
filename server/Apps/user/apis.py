from datetime import timedelta
from typing import Union, Annotated
from urllib.parse import unquote_plus, quote_plus

from fastapi import (
    APIRouter,
    Request,
    HTTPException,
    Depends,
    status
)
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.templating import Jinja2Templates

from config import GLOBAL_PREFIX
from .models import UserModel
from .schemas import UserSchema, TokenSchema
from .services import (
    fake_users_db,
    authenticate_user,
    create_access_token
)
from config import ACCESS_TOKEN_EXPIRE_HOURS

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.post('/login', response_model=TokenSchema, dependencies=[], description='用户登录')
async def user_login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    access_token_expires = timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    # 用户名查重
    if await UserModel.exists(username=user.username):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, detail=f"该用户名已存在: {user.username}"
        )

    return TokenSchema(access_token=access_token, token_type="bearer")


@router.get("/current_user", response_model=UserSchema)
async def get_current_user(current_user: UserSchema):
    return current_user


# ----------------------------------------------

fake_logged = 0  # randint(0, 1)


@router.get('/oauth.html', dependencies=[],
            description='浏览器插件授权页面')
def oauth(request: Request, redirect: str):
    global fake_logged
    if fake_logged:
        # unquote_plus()：还原js encodeURIComponent() 后的url
        redirect = unquote_plus(redirect)
        redirect_origin, redirect_hash = redirect.split('#')[:2]
        # 不加pmt_server 则是默认服务器
        redirect = redirect_origin + '#pmt_token=' + '1234567890'
        redirect += '&pmt_server=' + request.base_url.scheme + '://' + request.base_url.netloc
        redirect += '&' + redirect_hash

        # 重置fake_logged 状态
        fake_logged = 0
        return templates.TemplateResponse(
            request=request, name="test_oauth.html", context={"id": '123', 'redirect_uri': redirect}
        )
    else:
        # 接口自动unquote_plus 了，需要从新接口自动unquote_plus, 以免丢失url中的#
        redirect = quote_plus(redirect)
        url = GLOBAL_PREFIX + '/user/login.html?redirect=' + GLOBAL_PREFIX + '/user/oauth.html?redirect=' + redirect
        return RedirectResponse(url)


@router.get('/login.html', response_class=HTMLResponse, dependencies=[], description='用户登录页面')
def login_html(request: Request, redirect: str):
    global fake_logged
    fake_logged = 1
    # 接口自动unquote_plus 了，需要从新接口自动unquote_plus, 以免丢失url中的 #
    dist_url, redirect = redirect.split('redirect=')[:2]
    dist_url += 'redirect=' + quote_plus(redirect)
    return templates.TemplateResponse(
        request=request, name="test_login.html", context={"id": '123', 'redirect_uri': dist_url}
    )
