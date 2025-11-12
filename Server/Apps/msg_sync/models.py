from tortoise import fields
from tortoise.models import Model


class MsgSyncModel(Model):
    id: int = fields.IntField(primary_key=True, auto_increment=True)
    user_id: int = fields.IntField(index=True, default=0, description='用户ID')
    msg: str = fields.CharField(max_length=1024, default=' ', description='消息内容')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')
    modified_at = fields.DatetimeField(auto_now=True, description='最新修改时间')
    created_at = fields.DatetimeField(auto_now_add=True, description='创建时间')

    class Meta:
        table = "msg_syncs"
        table_description = "消息同步"
        ordering = ["-modified_at"]

    def __str__(self):
        return self.msg
