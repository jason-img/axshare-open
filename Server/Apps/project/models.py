from datetime import datetime

from tortoise import fields
from tortoise.models import Model
from .enums import ShareStatus


class ProjectModel(Model):
    id: int = fields.IntField(primary_key=True, auto_increment=True)
    code: str = fields.CharField(unique=True, max_length=8, default='项目编码')
    name: str = fields.CharField(max_length=50, description='项目名称')
    owner_id: int = fields.IntField(index=True, description='项目业主ID')
    owner_name: str = fields.CharField(max_length=25, description='项目业主用户名')
    teamwork_ids: str = fields.CharField(default='', index=True, max_length=255, description='协作者ID（逗号分隔)')
    teamwork_names: str | None = fields.CharField(null=True, max_length=1024, description='协作者用户名（逗号分隔)')
    shared: ShareStatus = fields.IntEnumField(ShareStatus, default=ShareStatus.NotShared, description='分项状态')
    share_pwd: str | None = fields.CharField(null=True, max_length=25, description='分享密码')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')
    backup_file: str | None = fields.CharField(null=True, max_length=255, description='停用后项目目录备份文件名')
    deleted: bool = fields.BooleanField(default=False, index=True, description='是否删除')
    last_sync_at: datetime | None = fields.DatetimeField(null=True, description='最新同步原型时间')
    modified_by: int = fields.IntField(index=True, description='最近修改用户ID')
    modified_at = fields.DatetimeField(auto_now=True, description='最新修改时间')
    created_by: int = fields.IntField(index=True, description='创建用户ID')
    created_at = fields.DatetimeField(auto_now_add=True, description='创建时间')

    class Meta:
        table = "projects"
        table_description = "原型项目表"
        ordering = ["-last_sync_at"]

    def __str__(self):
        return self.name

    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'owner_id': self.owner_id,
            'owner_name': self.owner_name,
            'teamwork_ids': self.teamwork_ids,
            'teamwork_names': self.teamwork_names,
            'shared': self.shared.value,
            'share_pwd': self.share_pwd,
            'disabled': self.disabled,
            'last_sync_at': self.last_sync_at.isoformat(),
            'modified_by': self.modified_by,
            'modified_at': self.modified_at.isoformat(),
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat(),

        }


class VersionModel(Model):
    id: int = fields.IntField(primary_key=True, auto_increment=True)
    project_code: str = fields.CharField(index=True, max_length=8, description='项目Code')
    code: str = fields.CharField(max_length=25, index=True, default='0', description='版本编码')
    name: str = fields.CharField(max_length=50, index=True, default='主干', description='版本名称')
    owner_id: int = fields.IntField(index=True, description='版本业主ID')
    owner_name: str = fields.CharField(max_length=25, description='版本业主用户名')
    teamwork_ids: str = fields.CharField(default='', index=True, max_length=255, description='版本协作者ID（逗号分隔)')
    teamwork_names: str | None = fields.CharField(null=True, max_length=1024, description='版本协作者用户名（逗号分隔)')
    shared: ShareStatus = fields.IntEnumField(ShareStatus, default=ShareStatus.NotShared, description='分项状态')
    share_pwd: str | None = fields.CharField(null=True, max_length=25, description='分享密码')
    axure_version: int | None = fields.IntField(null=True, description='项目Axure版本')
    lock_code: int = fields.BigIntField(default=0, index=True, description='锁定码')
    lock_owner: int = fields.IntField(default=0, index=True, description='锁定用户')
    last_sync_lock_code: int = fields.BigIntField(default=0, index=True, description='最近一次更新使用的锁定码')
    backup_file: str | None = fields.CharField(null=True, max_length=255, description='停用后版本目录备份文件名')
    static_inject_type: str = fields.CharField(max_length=25, description='静态文件注入方式：LINK=软链，INJECT=注入')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')
    deleted: bool = fields.BooleanField(default=False, index=True, description='是否删除')
    modified_by: int = fields.IntField(index=True, description='最近修改用户ID')
    modified_at = fields.DatetimeField(auto_now=True, description='最新修改时间')
    created_by: int = fields.IntField(index=True, description='创建用户ID')
    created_at = fields.DatetimeField(auto_now_add=True, description='创建时间')

    class Meta:
        table = "versions"
        table_description = "项目版本表"
        unique_together = [
            ["project_code", "code"]
        ]  # 联合唯一约束
        ordering = ["-modified_at"]

    def __str__(self):
        return self.code

    def to_dict(self):
        return {
            'id': self.id,
            'project_code': self.project_code,
            'code': self.code,
            'name': self.name,
            'owner_id': self.owner_id,
            'owner_name': self.owner_name,
            'teamwork_ids': self.teamwork_ids,
            'teamwork_names': self.teamwork_names,
            'shared': self.shared.value,
            'share_pwd': self.share_pwd,
            'axure_version': self.axure_version,
            'lock_code': self.lock_code,
            'lock_owner': self.lock_owner,
            'disabled': self.disabled,
            'modified_by': self.modified_by,
            'modified_at': self.modified_at.isoformat(),
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat(),
        }
