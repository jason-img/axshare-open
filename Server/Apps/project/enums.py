from enum import IntEnum


class ShareStatus(IntEnum):
    NotShared = 0  # 未分享
    PublicShared = 1  # 公开分享
    PrivateShared = 2  # 密码分享
