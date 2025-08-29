import gzip
import os
import tarfile
import chardet


def tar_gz_pack(output_filename, source_dir):
    """

    """
    print('tar_gz_pack ->', source_dir, output_filename)
    with tarfile.open(output_filename, "w:gz") as tar:
        tar.add(source_dir, arcname=os.path.basename(source_dir))


def unpack_gz(file_name: str) -> None:
    """
    unpack gz zip file
    """
    print('unpack gz zip file ->', file_name)
    # 获取文件的名称，去掉.gz
    f_name = file_name.replace(".gz", "")

    # 创建gzip对象
    gz_file = gzip.GzipFile(file_name)

    # gzip对象用read()打开后，写入open()建立的文件
    open(f_name, "wb+").write(gz_file.read())

    # 关闭gzip对象
    gz_file.close()


def unpack_tar(file_name: str) -> None:
    """
    unpack tar zip file
    """
    print('unpack tar zip file ->', file_name)
    tar = tarfile.open(file_name)
    names = tar.getnames()

    if os.path.isdir(file_name + "_files"):
        pass
    else:
        os.mkdir(file_name + "_files")

    # 由于解压后是许多文件，预先建立同名文件夹
    for name in names:
        tar.extract(name, file_name + "_files/")
    tar.close()


def unpack_tar_gz(file_name: str) -> None:
    """

    """
    print('unpack .tar.gz zip file ->', file_name)
    # 创建gzip对象
    gz_file = gzip.GzipFile(file_name)

    gz_data = gz_file.read()

    gz_file.close()

    result = chardet.detect(gz_data)
    encoding = result['encoding']

    tar = tarfile.open(gz_data, encoding=encoding)
    names = tar.getnames()

    if not os.path.isdir(file_name + "_files"):
        os.mkdir(file_name + "_files")

    # 由于解压后是许多文件，预先建立同名文件夹
    for name in names:
        tar.extract(name, file_name + "_files/")
    tar.close()


if __name__ == '__main__':
    # tar_gz_pack('./test.tar.gz', "./upload/X1f9")
    # unpack_tar_gz('./test.tar.gz')
    unpack_gz('./test.tar.gz')
    unpack_tar('./test.tar')
