from typing import Annotated, Optional
from datetime import datetime
from fastapi import HTTPException, status, APIRouter, Body, Depends
from .models import MsgSyncModel
from .schemas import GetMsgSyncRes, UpdateMsgSyncReq, CreateMsgSyncReq
from Apps.user.models import UserModel
from Apps.user.services import get_current_active_user_or_none

router = APIRouter()


@router.get('/get_list', response_model=list[GetMsgSyncRes], description='返回消息列表')
async def get_msg_list(
        query: str | None = None
        , disabled: bool | None = None
        , id: int | None = None
        , page_number: int = 1
        , page_size: int = 30
        , current_user: Optional[UserModel] = Depends(get_current_active_user_or_none)
):
    user_query = 'm.user_id = 0'  # 默认查询公共消息
    if current_user:  # 登录用户则查询公共消息和用户自己的消息
        user_query = f'({user_query} or m.user_id = {current_user.uid})'
    msg_query = f"\n  and m.msg REGEXP '{query}'" if query else ""
    disabled_query = f'\n  and m.disabled = {disabled}' if disabled is not None else ''
    id_query = f"\n  and m.id = {id}" if id is not None else ''

    sql = f"""select m.*, u.username
from msg_syncs m
         left join users u on u.uid = m.user_id
where {user_query}{msg_query}{disabled_query}{id_query}
order by m.modified_at desc
limit {page_number - 1}, {page_size};"""

    return await MsgSyncModel.raw(sql=sql)


@router.post('/create', response_model=GetMsgSyncRes, description='创建消息')
async def create_msg(data: Annotated[CreateMsgSyncReq, Body()]):
    msg_obj = await MsgSyncModel.create(msg=data.msg, disabled=data.disabled)
    return msg_obj


@router.post('/update', response_model=GetMsgSyncRes, description='更新消息')
async def update_msg(data: Annotated[UpdateMsgSyncReq, Body()]):
    if data.msg is None and data.disabled is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='消息内容与状态不能同时为空！')

    msg_obj = await MsgSyncModel.get(id=data.id)

    data_dict = data.model_dump(exclude_unset=True, exclude_none=True, exclude={'id'})

    msg_obj.modified_at = datetime.now()

    await msg_obj.update_from_dict(data_dict).save()

    return msg_obj
