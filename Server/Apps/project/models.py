from tortoise import fields
from tortoise.models import Model
from .enums import ShareStatus


class ProjectModel(Model):
    id: int = fields.IntField(primary_key=True, auto_increment=True)
    code: str = fields.CharField(unique=True, max_length=8, default='项目编码')
    name: str = fields.CharField(max_length=50, description='项目名称')
    owner_id: int = fields.IntField(index=True, description='项目业主ID')
    owner_name: str = fields.CharField(max_length=25, description='项目业主用户名')
    teamwork_ids: str = fields.CharField(index=True, default='', max_length=255, description='协作者ID（逗号分隔)')
    teamwork_names: str = fields.CharField(null=True, defalut='', max_length=1024, description='协作者用户名（逗号分隔)')
    shared: ShareStatus = fields.IntEnumField(ShareStatus, default=ShareStatus.NotShared, description='分项状态')
    share_pwd: str = fields.CharField(null=True, max_length=25, description='分享密码')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')
    last_sync_date = fields.DatetimeField(auto_now_add=True, description='最新同步原型时间')
    modified_by: int = fields.IntField(index=True, description='最近修改用户ID')
    modified_at = fields.DatetimeField(auto_now=True, description='最新修改时间')
    created_by: int = fields.IntField(index=True, description='创建用户ID')
    created_at = fields.DatetimeField(auto_now_add=True, description='创建时间')

    class Meta:
        table = "projects"
        table_description = "原型项目表"
        ordering = ["-last_sync_date"]

    def __str__(self):
        return self.name


class VersionModel(Model):
    id: int = fields.IntField(primary_key=True, auto_increment=True)
    project_code: str = fields.CharField(index=True, max_length=8, description='项目Code')
    code: str = fields.CharField(max_length=25, index=True, default='0', description='版本编码')
    name: str = fields.CharField(max_length=50, index=True, default='主干', description='版本名称')
    owner_id: int = fields.IntField(index=True, description='版本业主ID')
    owner_name: str = fields.CharField(max_length=25, description='版本业主用户名')
    teamwork_ids: str = fields.CharField(index=True, default='', max_length=255, description='版本协作者ID（逗号分隔)')
    teamwork_names: str = fields.CharField(null=True, defalut='', max_length=1024, description='版本协作者用户名（逗号分隔)')
    shared: ShareStatus = fields.IntEnumField(ShareStatus, default=ShareStatus.NotShared, description='分项状态')
    share_pwd: str = fields.CharField(null=True, max_length=25, description='分享密码')
    axure_version: int = fields.IntField(null=True, description='项目Axure版本')
    lock_code: int = fields.BigIntField(default=0, index=True, description='锁定码')
    lock_owner: int = fields.IntField(default=0, index=True, description='锁定用户')
    last_sync_lock_code: int = fields.BigIntField(default=0, index=True, description='最近一次更新使用的锁定码')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')
    modified_by: int = fields.IntField(index=True, description='最近修改用户ID')
    modified_at = fields.DatetimeField(auto_now=True, description='最新修改时间')
    created_by: int = fields.IntField(index=True, description='创建用户ID')
    created_at = fields.DatetimeField(auto_now_add=True, description='创建时间')

    class Meta:
        table = "versions"
        table_description = "项目版本表"
        ordering = ["-modified_at"]

    def __str__(self):
        return self.code
