import os
import platform
from Utils.no_log import create_path
from dotenv import load_dotenv

"""
读取.env
"""

# 导入配置文件
load_dotenv()

"""
基础设置
"""
# 开发环境标识
IS_DEV: bool = os.getenv('IS_DEV') == 'True'
# 调试模式标识
IS_DEBUG: bool = IS_DEV
# 全局API地址前缀（需要同步修改前端）
GLOBAL_PREFIX: str = '/api'

"""
业务配置
"""
# 项目、版本 编码位数（需要同步修改前端校验）
CODE_LENGTH = 4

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
# 静态文件路径（需要同步修改前端）
STATIC_PATH: str = '/static'
# 静态文件目录（可能需要同步修改前端）
STATIC_DIR: str = create_path('static', BASE_PATH)
# 上传路径（好像没啥卵用了）
UPLOAD_PATH: str = "/upload"
# 上传文件目录
UPLOAD_DIR: str = create_path('upload', BASE_PATH) if IS_DEV else os.getenv('UPLOAD_DIR')
# 上传文件备份目录
DISABLED_BACKUP_DIR: str = create_path('backup', BASE_PATH) if IS_DEV else os.getenv('DISABLED_BACKUP_DIR')
# 分享路径（需要同步修改前端）
SHARE_PATH: str = "/share"
# 静态文件注入方式：LINK=软链，INJECT=注入static 地址到start.html
STATIC_INJECT_TYPE: str = 'INJECT' if IS_DEV else os.getenv('STATIC_INJECT_TYPE')

"""
TokenSchema
"""
# 获取token的地址（需要同步修改前端）
AUTH_URL: str = GLOBAL_PREFIX + f'/user/login'
# Token过期时间（天）
ACCESS_TOKEN_EXPIRE_DAYS: int = int(os.getenv('ACCESS_TOKEN_EXPIRE_DAYS'))
ACCESS_TOKEN_EXPIRE_DAYS = ACCESS_TOKEN_EXPIRE_DAYS if ACCESS_TOKEN_EXPIRE_DAYS else 7
# TokenSchema 加密密钥（部署时请重新生成: openssl rand -hex 32）
SECRET_KEY: str = os.getenv('SECRET_KEY')
# TokenSchema 加密方式
ALGORITHM: str = "HS256"

"""
数据库配置
"""
# 数据库类型
DB_TYPE: str = os.getenv('DB_TYPE')
# 数据库用户名
DB_USERNAME: str = os.getenv('DB_USERNAME')
# 数据库密码
DB_PASSWORD: str = os.getenv('DB_PASSWORD')
# 数据库名称（数据库需要先创建好）
DB_NAME: str = os.getenv('DB_NAME')
# 数据库端口
DB_PORT = os.getenv('DB_PORT')
# 数据库服务器地址
DB_HOST: str = os.getenv('DB_HOST')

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
        "default": {
            "engine": f"tortoise.backends.mysql",
            "credentials": {
                "host": DB_HOST,
                "port": DB_PORT,
                "user": DB_USERNAME,
                "password": DB_PASSWORD,
                "database": DB_NAME,
            },
        }
        # Using a DB_URL string
        # "sqlite": 'sqlite://db.sqlite3',
        # "pg": "postgres://postgres:JasonBlue~~@localhost:5432/axshare_open",
    },
    "apps": {
        # models列表
        "models": {"models": MODELS, "default_connection": "default"}
    },
    "use_tz": False,  # 直接存储本地时间
    "timezone": "Asia/Shanghai"  # 时区
}
