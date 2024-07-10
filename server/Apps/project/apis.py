from typing import Annotated

from fastapi import (
    APIRouter,
    Form,
    HTTPException,
    status,
    Header,
    BackgroundTasks
)
from tortoise.contrib.fastapi import HTTPNotFoundError

from Utils.utils import random_str, create_path
from config import UPLOAD_DIR
from .models import ShareStatus
from .services import link_axure_base_file, rebase_branch

router = APIRouter()

fake_list = [
    {'id': 'abc1', 'name': '项目1', 'axure_version': 8, 'current_branch': 1234567890, 'shared': ShareStatus.NotShared},
    {'id': 'abc2', 'name': '项目2', 'axure_version': 9, 'current_branch': 1234567890,
     'shared': ShareStatus.PublicShared},
    {'id': 'abc3', 'name': '项目3', 'axure_version': 10, 'current_branch': 1234567890,
     'shared': ShareStatus.PrivateShared},
    {'id': 'abc4', 'name': '新项目', 'axure_version': None, 'current_branch': None, 'shared': None},
]


@router.get("/list", response_model=list[dict], description='返回项目列表')
def project_list(query: str | None = None):
    return [x for x in fake_list if query in x['name']] if query else fake_list


@router.get("/detail", response_model=dict, description='返回项目详情')
def project_detail(pid: str):
    print('pid->', pid)
    for item in fake_list:
        if item['id'] == pid:
            return item
    else:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无此项目')


@router.post("/update", response_model=dict, description='更新项目')
def project_update(pid: str, ua: Annotated[str | None, Header()] = None):
    print('id ->', pid, 'ua ->', ua)
    for item in fake_list:
        if item['id'] == pid:
            return item
    else:
        raise HTTPException(status.HTTP_404_NOT_FOUND, '无此项目')


@router.post("/create", response_model=dict, status_code=status.HTTP_201_CREATED, description='创建项目')
def project_create(name: str = Form()):
    fake_project = {"id": random_str(), 'name': name, 'axure_version': None, 'current_branch': None, 'shared': 0}
    create_path(fake_project['id'], UPLOAD_DIR)
    fake_list.append(fake_project)
    return fake_project


@router.post("/delete", response_model=dict, description='删除项目')
def project_delete(project_id: str = Form()):
    return {"project_id": project_id}


@router.post('/branch/sync_success', response_model=dict, description='项目版本分支同步结束')
def project_branch_sync_success(
        *,
        project_id: str,
        branch: int,
        axure_version: int,
        background_tasks: BackgroundTasks
):
    background_tasks.add_task(link_axure_base_file, project_id, axure_version)
    background_tasks.add_task(rebase_branch, project_id, branch)
    return {'project_id': project_id, 'branch': branch}


@router.post("/branch/rollback", response_model=dict, description='回退项目版本分支')
def project_branch_rollback(project_id: str = Form(...), branch: int = Form(...)):
    return {"project_id": project_id, "branch": branch}
