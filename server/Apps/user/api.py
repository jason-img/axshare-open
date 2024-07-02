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
from urllib.parse import unquote_plus

# from tortoise.contrib.fastapi import HTTPNotFoundError

router = APIRouter()


@router.post('/login', response_model=dict, description='用户登录')
def login(username: str = Form(), password: str = Form()):
    return {"username": username, "password": password}


@router.post('/auth', response_model=dict, description='浏览器插件授权')
def auth(redirect: str = None):
    return {"redirect": redirect}


@router.get('/oauth', response_class=HTMLResponse)
def oauth(request: Request, redirect_uri: str):
    # unquote_plus()：还原js encodeURIComponent() 后的url
    redirect_uri = unquote_plus(redirect_uri)
    # 不加pmt_server 则是默认服务器
    redirect_uri += '#pmt_server=http://127.0.0.1:8000'
    redirect_uri += '#pmt_token=1234567890'

    templates = Jinja2Templates(directory="templates")

    return templates.TemplateResponse(
        request=request, name="oauth_test.html", context={"id": '123', 'redirect_uri': redirect_uri}
    )
