# -*- coding:utf-8 -*-
# @FilePath: /backend/Utils/utils.py
# @Author: Jason
# @Date: 2020-08-15 00:47:26
# @LastEditors: Jason
# @LastEditTime: 2020-11-03 15:04:52
# @Description: .

import os
import shutil
import random
import string
from loguru import logger

BASE_PATH: str = os.path.dirname(".")


def move_dir_to_parent(child_dir: str, delete_child: bool = True):
    """
    将子目录下全部内容移到父目录
    :param child_dir: 子目录
    :param delete_child: 是否删除子目录
    :return: None
    """
    parent_dir = os.path.dirname(child_dir)

    # 遍历源目录
    for root, dirs, files in os.walk(child_dir):
        # 计算出每个文件/目录相对于源目录的相对路径
        rel_path = os.path.relpath(root, child_dir)
        # 构建目标路径
        dest_path = os.path.join(parent_dir, rel_path)

        # 对于文件，直接复制
        for file in files:
            src_file = os.path.join(root, file)
            dst_file = os.path.join(dest_path, file)

            try:
                # 确保目标目录存在（exist_ok=True 防止在目录已存在时抛出异常）
                os.makedirs(os.path.dirname(dst_file), exist_ok=True)
                shutil.copy2(src_file, dst_file)  # copy2 保留文件的元数据
            except Exception as e:
                print(e)
                print('src_file ->', src_file)
                print('dst_file ->', dst_file)

    if delete_child:
        shutil.rmtree(child_dir)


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


def random_str(size: int = 4) -> str:
    """
    生成指定位数随机字符串
    """
    # 定义所有可能的字符集合：小写字母、大写字母和数字
    characters = string.ascii_letters + string.digits

    # 生成随机字符串
    random_string = ''.join(random.choice(characters) for _ in range(size))

    return random_string
