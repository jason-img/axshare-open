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
# 全局API地址前缀
GLOBAL_PREFIX: str = '/api'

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
# 获取token的连接 fake
AUTH_URL: str = f'{GLOBAL_PREFIX}/user/login'
# Token过期时间（小时）
ACCESS_TOKEN_EXPIRE_HOURS = 24
# Token 加密密钥 openssl rand -hex 32
SECRET_KEY: str = "1dd9aa4d006b98c7439ebf720778201133ccc68410a434015cf5545b55de5760"
# Token 加密方式
ALGORITHM: str = "HS256"
