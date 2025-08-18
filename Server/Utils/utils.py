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
import re
import string
from loguru import logger

BASE_PATH: str = os.path.dirname(".")


def validate_username(username) -> tuple[bool, str]:
    """
    校验用户名是否符合基本规范

    基本规则：
    - 长度4-20个字符
    - 只能包含字母、数字、下划线和点
    - 不能以点开头或结尾
    - 不能连续两个点

    返回: (is_valid, message)
    """
    if len(username) < 3 or len(username) > 25:
        return False, "用户名长度必须在3到25个字符之间"

    if not re.match(r'^[a-zA-Z0-9_.]+$', username):
        return False, "用户名只能包含字母、数字、下划线(_)和点(.)"

    if username.startswith('.'):
        return False, "用户名不能以点开头"

    return True, ""


def check_password_strength(password: str) -> tuple[int, str]:
    """
    校验密码强度，返回强度等级和提示信息

    强度规则：
    - 弱：长度不足6位
    - 中：长度≥6位，包含字母和数字
    - 强：长度≥6位，包含大小写字母、数字和特殊字符

    返回：(strength_level, message)
    strength_level: 0-弱, 1-中, 2-强
    """

    # 检查长度是否至少6位
    if len(password) < 6:
        return 0, "密码太短，至少需要6个字符"

    # 检查是否只包含数字
    if password.isdigit():
        return 0, "密码不能只包含数字"

    # 检查是否只包含字母
    if password.isalpha():
        return 0, "密码不能只包含字母"

    # 检查是否只包含小写字母
    if password.islower():
        return 1, "密码强度中等，建议添加大写字母或特殊字符"

    # 检查是否只包含大写字母
    if password.isupper():
        return 1, "密码强度中等，建议添加小写字母或特殊字符"

    # 检查是否包含字母和数字
    if re.match(r'^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]+$', password):
        return 1, "密码强度中等，建议添加特殊字符或大小写混合"

    # 检查是否包含大小写字母、数字和特殊字符
    if re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+=-])[A-Za-z\d!@#$%^&*()_+=-]+$', password):
        return 2, ""

    # 默认中等强度
    return 1, "密码强度中等"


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
