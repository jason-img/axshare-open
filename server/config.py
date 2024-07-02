import os
import platform

from Utils.utils import create_path

"""
基础设置
"""
# 开发环境标识
IS_DEV: bool = True
# 调试模式标识
IS_DEBUG: bool = IS_DEV
# API版本号
API_VERSION: str = "v1"
# 全局API前缀
GLOBAL_PREFIX: str = '/api'  # f"/api/{API_VERSION}"

"""
环境设置
"""
# 系统类型：Windows/Linux
SYS_TYPE = platform.system()
# 基础目录
BASE_PATH: str = os.getcwd()
# 日志文件名
LOG_FILE_NAME: str = "app.log"
# 日志路径
LOG_PATH: str = "logs"
# 日志目录
LOG_DIR: str = create_path(LOG_PATH, BASE_PATH)
# 静态文件路径
STATIC_PATH: str = '/static'
# 静态文件目录
STATIC_DIR: str = create_path('static', BASE_PATH)
# 上传路径
UPLOAD_PATH: str = "/upload"
# 上传文件目录
UPLOAD_DIR: str = create_path('upload', BASE_PATH)

"""
Token
"""
# 获取token的连接
AUTH_URL: str = "/login"
# Token过期时间（小时）
TOKEN_EXPIRE_HOURS = 168
# Token类型标识
TOKEN_TYPE: str = "Bearer"
# Token 加密密钥
SECRET_KEY: str = "ahsdkjhdf443hdhufjds89u839074ounfls556dsd5f5gd4fgdr"
# Token 加密方式
ALGORITHM: str = "HS256"
