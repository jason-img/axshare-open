from tortoise.models import Model
from tortoise import fields


class User(Model):
    uid = fields.IntField(primary_key=True)
    username = fields.CharField(max_length=255)
    fullname = fields.CharField(max_length=255)
    password = fields.CharField(max_length=255)
    disabled = fields.BooleanField(default=False)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        ordering = ["uid"]
