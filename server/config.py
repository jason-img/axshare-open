import os
import platform
# import yaml
from Utils.utils import create_path

"""
读取yaml配置
"""

# 导入配置文件
# with open("config.yml", "r", encoding="utf-8") as config_file:
#     configs = yaml.safe_load(config_file)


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
TokenSchema
"""
# 获取token的连接 fake
AUTH_URL: str = f'{GLOBAL_PREFIX}/user/login'
# Token过期时间（小时）
ACCESS_TOKEN_EXPIRE_HOURS = 24
# TokenSchema 加密密钥 openssl rand -hex 32
SECRET_KEY: str = "1dd9aa4d006b98c7439ebf720778201133ccc68410a434015cf5545b55de5760"
# TokenSchema 加密方式
ALGORITHM: str = "HS256"

"""
数据库配置
"""
# 数据库用户名
DB_USERNAME: str = 'jason'
# 数据库密码
DB_PASSWORD: str = 'JasonBlue~~'
# 数据库名称
DB_NAME: str = 'axshare_open'
# 数据库端口
DB_PORT = 3306
# 数据库服务器地址
DB_HOST: str = '127.0.0.1'
# 数据库类型
DB_TYPE: str = 'mysql'


"""
Tortoise-ORM
"""
# 汇总每个app的models
MODELS: list = [
    "Apps.user.models",
    "Apps.project.models",
    # 添加aerich models
    "aerich.models",
]

TORTOISE_ORM: dict = {
    # 数据库链接信息
    # asyncpg / aiomysql / aiosqlite or other if there is appropriate asyncio driver for this db.
    "connections": {
        # "local_mysql": {
        #     "engine": f"tortoise.backends.{DB_TYPE}",
        #     "credentials": {
        #         "host": DB_HOST,
        #         "port": DB_PORT,
        #         "user": DB_USERNAME,
        #         "password": DB_PASSWORD,
        #         "database": DB_NAME,
        #     },
        # }
        # Using a DB_URL string
        "sqlite": 'sqlite://db.sqlite3',
        # "pg": "postgres://postgres:JasonBlue~~@localhost:5432/axshare_open",
    },
    "apps": {
        # models列表
        "models": {"models": MODELS, "default_connection": "sqlite"}
    },
}
