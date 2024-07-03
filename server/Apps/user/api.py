from random import randint
from typing import Union

from fastapi import (
    APIRouter,
    Request,
    Form,
    HTTPException,
    status,
    Security,
    Depends,
    BackgroundTasks,
    Header,
)

from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from urllib.parse import unquote_plus, quote_plus

# from tortoise.contrib.fastapi import HTTPNotFoundError

from config import GLOBAL_PREFIX

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.post('/login', response_model=dict, description='用户登录')
def login_api(username: str = Form(), password: str = Form()):
    return {"username": username, "password": password}


@router.post('/auth', response_model=dict, description='浏览器插件授权')
def auth_api(redirect: str = None):
    return {"redirect": redirect}


fake_logged = 0  # randint(0, 1)


@router.get('/oauth', response_class=Union[HTMLResponse, RedirectResponse])
def oauth(request: Request, redirect_uri: str):
    global fake_logged
    print('/oauth redirect_uri ->', redirect_uri)
    if fake_logged:
        # unquote_plus()：还原js encodeURIComponent() 后的url
        redirect_uri = unquote_plus(redirect_uri)
        redirect_origin, redirect_hash = redirect_uri.split('#')[:2]
        # 不加pmt_server 则是默认服务器
        redirect_uri = redirect_origin + '#pmt_token=' + '1234567890'
        redirect_uri += '&pmt_server=' + 'http://localhost:8000'
        redirect_uri += '&' + redirect_hash

        # 重置fake_logged 状态
        fake_logged = 0
        return templates.TemplateResponse(
            request=request, name="test_oauth.html", context={"id": '123', 'redirect_uri': redirect_uri}
        )
    else:
        # 接口自动unquote_plus 了，需要从新接口自动unquote_plus, 以免丢失url中的#
        redirect_uri = quote_plus(redirect_uri)
        url = GLOBAL_PREFIX + '/user/login.html?redirect_uri=' + GLOBAL_PREFIX + '/user/oauth?redirect_uri=' + redirect_uri
        return RedirectResponse(url)


@router.get('/login.html', response_class=HTMLResponse)
def login_html(request: Request, redirect_uri: str):
    global fake_logged
    fake_logged = 1
    # 接口自动unquote_plus 了，需要从新接口自动unquote_plus, 以免丢失url中的 #
    dist_url, redirect_uri = redirect_uri.split('redirect_uri=')[:2]
    dist_url += 'redirect_uri=' + quote_plus(redirect_uri)
    return templates.TemplateResponse(
        request=request, name="test_login.html", context={"id": '123', 'redirect_uri': dist_url}
    )
