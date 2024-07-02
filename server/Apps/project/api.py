import time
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

router = APIRouter()


@router.get("/list", response_model=list[dict], description='返回项目列表')
def project_list(q: str | None = None):
    print('q ->', q)
    fake_list = [
        {'id': 1, 'name': '项目1', 'version': 8},
        {'id': 2, 'name': '项目2', 'version': 9},
        {'id': 3, 'name': '项目3', 'version': 10},
        {'id': 4, 'name': '新项目'},
    ]

    return fake_list


@router.post("/create", response_model=dict, description='创建项目')
def project_create(name: str = Form()):
    return {"id": int(time.time()), 'name': name}


@router.post("/delete", response_model=dict, description='删除项目')
def project_delete(project_id: str = Form()):
    return {"project_id": project_id}


@router.post("/branch/rollback", response_model=dict, description='回退项目版本分支')
def project_branch_rollback(project_id: str = Form(...), branch: int = Form(...)):
    return {"project_id": project_id, "branch": branch}
