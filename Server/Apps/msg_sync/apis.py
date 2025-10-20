from typing import Annotated
from datetime import datetime
from fastapi import HTTPException, status, APIRouter, Body
from .models import MsgSyncModel
from .schemas import GetMsgSyncRes, UpdateMsgSyncReq, CreateMsgSyncReq

router = APIRouter()


@router.get('/get_list', response_model=list[GetMsgSyncRes], description='返回消息列表')
async def get_msg_list(
        query: str | None = None,
        disabled: bool | None = None,
        id: int | None = None,
        page_number: int = 1,
        page_size: int = 30
):
    msg_query = f"\n  and name like '%{query}%'" if query else ""
    disabled_query = f'\n  and disabled = {disabled}' if disabled is not None else ''
    id_query = f"\n  and id = {id}" if id is not None else ''

    sql = f"""select * from msg_syncs 
where 1 = 1
  {msg_query}{disabled_query}{id_query}
order by modified_at desc limit {page_number - 1}, {page_size};"""

    return await MsgSyncModel.raw(sql)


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
