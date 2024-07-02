from fastapi import (
    APIRouter,
    Form,
    HTTPException,
    status,
    Security,
    Depends,
    BackgroundTasks,
    Header,
)

# from tortoise.contrib.fastapi import HTTPNotFoundError

router = APIRouter()


@router.post('/login', response_model=dict, description='用户登录')
def login(username: str = Form(), password: str = Form()):
    return {"username": username, "password": password}


@router.post('/auth', response_model=dict, description='浏览器插件授权')
def auth(redirect: str = None):
    return {"redirect": redirect}
