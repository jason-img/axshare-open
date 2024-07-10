from tortoise import fields
from tortoise.models import Model
from Apps.user.models import UserModel
from .enums import ShareStatus


class ProjectModel(Model):
    pid: str = fields.CharField(primary_key=True, max_length=8)
    name: str = fields.CharField(max_length=25, description='项目名称')
    owner_id: int = fields.IntField(index=True, description='业主ID')
    shared: ShareStatus = fields.IntEnumField(ShareStatus, description='分项状态')
    share_code: str = fields.CharField(max_length=25, description='分享密码')
    axure_version: int = fields.IntField(description='项目Axure版本')
    current_branch: int = fields.IntField(description='当前项目分支')

    class Meta:
        table = "projects"
        table_description = "原型项目表"
        ordering = ["-pid"]

    def __str__(self):
        return self.name
