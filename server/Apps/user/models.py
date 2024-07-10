from tortoise.models import Model
from tortoise import fields


class UserModel(Model):
    uid: int = fields.IntField(primary_key=True)
    username: str = fields.CharField(unique=True, max_length=25, description='用户名')
    fullname: str = fields.CharField(max_length=25, description='全名')
    hashcode: str = fields.CharField(max_length=255, description='hash密码')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')

    class Meta:
        table = "users"
        ordering = ["uid"]

    def __str__(self):
        return self.username
