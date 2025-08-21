import os


def create_path(path: str, base_dir: str = os.path.dirname(".")) -> str:
    """
    创建传入的路径目录，已存在或成功创建返回目录，否则返回base dir
    """

    full_path = os.path.join(base_dir, path)
    if not os.path.exists(full_path):
        try:
            os.makedirs(full_path)
        except PermissionError:
            print("No permission to create path: {}", full_path)
            return base_dir
        except Exception as e:
            print("Unhandled error! Create path: {}", full_path)
            raise e
    return full_path
