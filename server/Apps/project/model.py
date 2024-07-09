from enum import IntEnum
from tortoise import fields
from tortoise.models import Model
from Apps.user.model import User


class ShareStatus(IntEnum):
    NotShared = 0  # 未分享
    PublicShared = 1  # 公开分享
    PrivateShared = 2  # 私密分享


class ProjectModel(Model):
    pid: str = fields.CharField(primary_key=True, max_length=8)
    name: str = fields.CharField(max_length=25, unique=True, description='项目名称')
    shared: ShareStatus = fields.IntEnumField(ShareStatus, description='分项状态')
    share_code: str = fields.CharField(max_length=25, description='分享密码')
    axure_version: int = fields.IntField(description='项目Axure版本')
    current_branch: int = fields.IntField(description='当前项目分支')
    owner: fields.ForeignKeyRelation[User] = fields.ForeignKeyField("user.User", related_name="projects")

    class Meta:
        table = "projects"
        ordering = ["pid"]

    def __str__(self):
        return self.name
