# -*- coding:utf-8 -*-
# @FilePath: /backend/Utils/utils.py
# @Author: Jason
# @Date: 2020-08-15 00:47:26
# @LastEditors: Jason
# @LastEditTime: 2020-11-03 15:04:52
# @Description: .

import os
from loguru import logger

BASE_PATH: str = os.path.dirname(".")


def create_path(path: str, base_dir: str = BASE_PATH) -> str:
    """
    创建传入的路径目录，已存在或成功创建返回目录，否则返回base dir
    """

    full_path = os.path.join(base_dir, path)
    if not os.path.exists(full_path):
        try:
            os.makedirs(full_path)
        except PermissionError:
            logger.error("No permission to create path: {}", full_path)
            return base_dir
        except Exception as e:
            logger.error("Unhandled error! Create path: {}", full_path)
            raise e
    return full_path
