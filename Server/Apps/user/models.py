from tortoise.models import Model
from tortoise import fields


class UserModel(Model):
    uid: int = fields.IntField(primary_key=True)
    username: str = fields.CharField(unique=True, index=True, max_length=25, description='用户名')
    fullname: str = fields.CharField(max_length=25, null=True, description='全名')
    avatar: str = fields.CharField(max_length=1024, null=True, description='头像URL')
    roles: str = fields.CharField(max_length=25, default='user', description='用户角色')
    hashed_password: str = fields.CharField(max_length=255, description='密码hash 值')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')
    modified_at = fields.DatetimeField(auto_now=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "users"
        table_description = "用户表"
        ordering = ["-modified_at"]

    def __str__(self):
        return self.username
