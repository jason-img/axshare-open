import time
from enum import Enum
from fastapi import (
    APIRouter,
    File,
    Form,
    UploadFile,
    HTTPException,
    status,
    Security,
    Depends,
    BackgroundTasks,
    Header,
)
# from tortoise.contrib.fastapi import HTTPNotFoundError

from .schema import BranchRollbackReq
from Utils.utils import random_str

router = APIRouter()


class ShareStatus(Enum):
    NotShared = 0
    PublicShared = 1
    PrivateShared = 2


fake_list = [
    {'id': random_str(), 'name': '项目1', 'version': 8, 'shared': ShareStatus.NotShared},
    {'id': random_str(), 'name': '项目2', 'version': 9, 'shared': ShareStatus.PublicShared},
    {'id': random_str(), 'name': '项目3', 'version': 10, 'shared': ShareStatus.PrivateShared},
    {'id': random_str(), 'name': '新项目', 'version': None, 'shared': None},
]


@router.get("/list", response_model=list[dict], description='返回项目列表')
def project_list(query: str | None = None):
    return [x for x in fake_list if query in x['name']] if query else fake_list


@router.get("/detail?id={pid}", response_model=dict, description='返回项目详情')
def project_detail(pid: str):
    print('id->', pid)
    for item in fake_list:
        if item['id'] == pid:
            return item


@router.post("/update", response_model=dict, description='更新项目')
def project_update(pid: str):
    print('id->', pid)
    for item in fake_list:
        if item['id'] == pid:
            return item


@router.post("/create", response_model=dict, description='创建项目')
def project_create(name: str = Form()):
    fake_project = {"id": random_str(), 'name': name, 'version': None, 'shared': 0}
    fake_list.append(fake_project)
    return fake_project


@router.post("/delete", response_model=dict, description='删除项目')
def project_delete(project_id: str = Form()):
    return {"project_id": project_id}


@router.post("/branch/rollback", response_model=dict, description='回退项目版本分支')
def project_branch_rollback(project_id: str = Form(...), branch: int = Form(...)):
    return {"project_id": project_id, "branch": branch}
