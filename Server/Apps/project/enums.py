from enum import IntEnum, StrEnum


class ShareStatus(IntEnum):
    NotShared = 0  # 未分享
    PublicShared = 1  # 公开分享
    PrivateShared = 2  # 密码分享


class DeleteVersionActions(StrEnum):
    deleteVersion = 'deleteVersion'
    cleanHtml = 'cleanHtml'
