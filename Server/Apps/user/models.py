from tortoise.models import Model
from tortoise import fields
from .enums import RoleEnum


class UserModel(Model):
    uid: int = fields.IntField(primary_key=True)
    username: str = fields.CharField(unique=True, index=True, max_length=25, description='用户名')
    fullname: str | None = fields.CharField(max_length=25, null=True, description='全名')
    avatar: str | None = fields.CharField(max_length=1024, null=True, description='头像URL')
    role: str = fields.CharEnumField(RoleEnum, max_length=25, description='用户角色')
    hashed_password: str = fields.CharField(max_length=255, description='密码hash 值')
    disabled: bool = fields.BooleanField(default=False, description='是否禁用')
    deleted: bool = fields.BooleanField(default=False, index=True, description='是否删除')
    last_login_at = fields.DatetimeField(null=True, description='最近登录时间')
    modified_at = fields.DatetimeField(auto_now=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "users"
        table_description = "用户表"
        ordering = ["-modified_at"]

    def __str__(self):
        return self.username

    def to_dict(self):
        return {
            'uid': self.uid,
            'username': self.username,
            'fullname': self.fullname,
            'avatar': self.avatar,
            'role': self.role,
            # 'hashed_password': self.hashed_password,
            'disabled': self.disabled,
            'modified_at': self.modified_at,
            'created_at': self.created_at,
        }

#
# class RoleModel(Model):
#     id: int = fields.IntField(primary_key=True)
#     code: str = fields.CharField(unique=True, max_length=25, description='角色编码')
#     name: str = fields.CharField(unique=True, max_length=25, description='角色名称')
#     disabled: bool = fields.BooleanField(default=False, description='是否禁用')
#     modified_at = fields.DatetimeField(auto_now=True)
#     created_at = fields.DatetimeField(auto_now_add=True)
#
#     class Meta:
#         table = "roles"
#         table_description = "角色表"
#         ordering = ["-modified_at"]
#
#     def __str__(self):
#         return self.code
#
#
# class UserRoleModel(Model):
#     id: int = fields.IntField(primary_key=True)
#     user_id: int = fields.IntField(description='用户ID')
#     role_id: int = fields.IntField(description='角色ID')
#     created_at = fields.DatetimeField(auto_now_add=True)
#
#     class Meta:
#         table = "user_roles"
#         table_description = "用户角色表"
#         ordering = ["-created_at"]
#
#     def __str__(self):
#         return f'{self.role_id}_{self.user_id}'
