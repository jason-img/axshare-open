import glob
import os
import shutil
import tarfile
from datetime import datetime

from bs4 import BeautifulSoup, Comment

from Apps.user.models import UserModel
from Utils.utils import move_dir_to_parent
from config import UPLOAD_DIR, STATIC_DIR, SYS_TYPE
from log import log
from .apis_comm import get_project
from .models import VersionModel

axure_static_dirs = ['plugins', 'resources']


async def rebase_temp_file(version_obj: VersionModel, lock_code: int) -> None:
    """
    将主分支变基到指定分支（即从lock_code 目录移到版本根目录）
    :param version_obj: VersionModel 对象
    :param lock_code: 锁定号
    :return: None
    """
    log.debug('rebase_temp_file...')

    # 先删除根目录的旧版文件
    items = ['data', 'files', 'images']
    version_root = os.path.join(UPLOAD_DIR, version_obj.project_code, version_obj.code)
    for dp, dn, filenames in os.walk(version_root):
        if dp == version_root:
            items += filenames
        else:
            break

    for item in items:
        shutil.rmtree(os.path.join(version_root, item), ignore_errors=True)

    # 将最新分支移动到根目录
    move_dir_to_parent(os.path.join(version_root, str(lock_code)))


async def update_project_sync_date(current_user: UserModel, project_code: str) -> None:
    """
    更新项目的最近同步时间
    :param current_user: 当前用户Model
    :param project_code: 项目编码
    :return: None
    """
    project = await get_project(current_user, {'code': project_code})
    project.last_sync_at = datetime.now()
    await project.save()


async def save_sync_files(fs, project_code: str, version_code: str, lock_code: int) -> None:
    """
    异步保存上传的文件
    :param fs: 当前用户Model
    :param project_code: 项目编码
    :param version_code: 版本编码
    :param lock_code: 锁定码
    :return: None
    TODO 如何保证在保存完成之后再移动目录？
    """
    for file in fs:
        filepath = os.path.join(UPLOAD_DIR, project_code, version_code, str(lock_code), file.filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, mode="wb+") as file_buffer:
            file_data = await file.read()
            file_buffer.write(file_data)


async def link_new_version_axure_statics(version_obj: VersionModel, new_axure_version) -> None:
    """
    更新Axure 静态文件链接
    :param version_obj: 要修改的版本Model
    :param new_axure_version: 新的axure 版本
    :return: None
    """
    version_root = os.path.join(UPLOAD_DIR, version_obj.project_code, version_obj.code)
    for link in axure_static_dirs:
        link = os.path.join(version_root, link)
        log.warning(f'link_new_version_axure_statics 删除旧链接 -> {link}')
        if os.path.exists(link) or os.path.islink(link):
            try:
                if SYS_TYPE == 'Windows':
                    await delete_dir_or_file(link)
                else:
                    os.remove(link)
            except Exception as e:
                log.error(e)
        else:
            log.error(f'Axure 静态文件链接不存在，无法删除 -> {link}')

    version_obj.axure_version = new_axure_version
    await link_axure_statics(version_obj)


async def rename_dir(old_name_path: str, new_name_path: str) -> None:
    """
    更名目录
    :param old_name_path: 旧名字 路径
    :param new_name_path: 新名字 路径
    :return: None
    """
    log.error(f'更名目录, {old_name_path} -> {new_name_path}')
    os.rename(old_name_path, new_name_path)


async def delete_dir_or_file(dir_or_file: str) -> None:
    """
    物理删除指定目录的目录或文件（无备份）
    :param dir_or_file: 要删除的目录
    :return: None
    """
    log.warning(f'物理删除 -> {dir_or_file}')
    if os.path.exists(dir_or_file):
        try:
            shutil.rmtree(dir_or_file)
        except Exception as e:
            raise e
        log.warning('删除成功')
    else:
        log.error(f'删除失败，目录不存在 -> {dir_or_file}')


async def create_tar_gz(source_dir: str, output_file: str, exclude_patterns: list = None,
                        del_target_if_exists: bool = True) -> None:
    """
    将目录打包为 .tar.gz 文件
    :param source_dir: 要打包的源目录路径
    :param output_file: 输出的 .tar.gz 文件路径
    :param exclude_patterns: 要排除的模式列表
    :param del_target_if_exists: 目标文件如果存在则删除，默认：是
    :return: None
    """
    log.debug(f'create_tar_gz: {source_dir} -> {output_file}')
    if not os.path.exists(source_dir):
        log.error(f'打包失败，{source_dir} 不存在！')
        return

    # 目标文件如果存在，则删除
    if del_target_if_exists and os.path.exists(output_file):
        await delete_dir_or_file(output_file)

    if exclude_patterns is None:
        exclude_patterns = ['.git', '__pycache__', '.DS_Store', 'Thumbs.db']

    def filter_func(tarinfo):
        # 排除隐藏文件和特定目录
        base_name = os.path.basename(tarinfo.name)
        if any(pattern in base_name for pattern in exclude_patterns):
            return None
        return tarinfo

    try:
        with tarfile.open(output_file, 'w:gz') as tar:
            tar.add(source_dir, arcname=os.path.basename(source_dir), filter=filter_func)
        log.debug(f"成功打包 {source_dir} 为 {output_file}")
        # 删除原文件
        await delete_dir_or_file(source_dir)
    except Exception as e:
        log.error(f"打包失败: {e}")


async def extract_tar_gz(pkg_filepath: str, extract_path: str = '.') -> None:
    """
    解压 .tar.gz 文件
    :param pkg_filepath: .tar.gz 文件路径
    :param extract_path: 解压目标路径，默认为当前目录
    :return: None
    """
    log.debug(f'extract_tar_gz -> {pkg_filepath}')
    if not os.path.exists(pkg_filepath):
        log.error(f'文件不存在 -> {pkg_filepath}')
        return

    try:
        with tarfile.open(pkg_filepath, 'r:gz') as tar:
            tar.extractall(extract_path)
        log.debug(f"成功解压 {pkg_filepath} 到 {extract_path}")
    except Exception as e:
        log.error(e)
        return

    try:
        log.debug('删除压缩文件')
        os.remove(pkg_filepath)
    except Exception as e:
        log.error(e)


def delete_temp_file(project_code: str, version_code: str, lock_code: int) -> None:
    """
    删除指定分支
    :param project_code: 项目Code
    :param version_code: 版本Code
    :param lock_code: 锁定号
    :return: None
    """
    log.debug('delete_temp_file...')

    delete_dir_or_file(os.path.join(UPLOAD_DIR, project_code, version_code, str(lock_code)))


def clean_old_temp_file(project_code: str, version_code: str | None = None) -> None:
    """
    TODO 清理过期分支
    :param project_code: 项目Code
    :param version_code: 版本Code，为空则清理整个项目的过期分支
    :return: None
    """
    log.warning('TODO clean_old_temp_file... 清理过期分支')

    pass


async def link_axure_statics(version_obj: VersionModel) -> None:
    """
    将对应版本的Axure plugins、resources 目录链接到项目
    :param version_obj: VersionModel
    :return: None
    """
    log.debug('link_axure_base_file...')

    for d in axure_static_dirs:
        src = os.path.join(STATIC_DIR, f'AxureRP{version_obj.axure_version}', d)
        dst = os.path.join(UPLOAD_DIR, version_obj.project_code, version_obj.code, d)
        if not os.path.exists(dst):
            if SYS_TYPE == 'Windows':
                # Windows不支持软链接，复制文件
                try:
                    log.debug(f'复制文件 -> {src} -> {dst}')
                    shutil.copytree(src, dst)
                except Exception as e:
                    log.debug(e)
                    log.debug(f'src: {src} -> dst: {dst}')
            else:
                # 创建软链接
                log.debug(f'创建软链接: {src} -> {dst}')
                try:
                    os.symlink(src, dst)
                except Exception as e:
                    log.error(e)


async def inject_html_file(version_root: str, html_title: str, axure_version: int = 9) -> None:
    """
    更新版本start.html文件，注入js、css
    :param version_root: 版本根目录
    :param html_title: start.html 文件 previewNotice title
    :param axure_version: Axure 版本
    :return: None
    """
    log.debug('inject_start_html...')

    if not os.path.exists(version_root):
        log.error(f'inject_start_html 未注入！version_root不存在-> {version_root}')
        return

    with open(os.path.join(version_root, 'start.html'), 'r+', encoding='utf8') as f:
        soup = BeautifulSoup(f, 'html.parser')

        # 删除注释标签及其内容
        comments = soup.find_all(text=lambda _text: isinstance(_text, Comment))
        for comment in comments:
            comment.extract()

        # 注入css
        last_link_tag = soup.select('link')[-1]
        css_tag = soup.new_tag('link')
        css_tag.attrs['rel'] = 'stylesheet'
        css_tag.attrs['href'] = f'/static/css/pmtoolkit_ax{axure_version}.css'
        last_link_tag.insert_after(css_tag)

        # 注入js
        last_src_tag = soup.select('script')[-1]
        js_tag = soup.new_tag('script')
        js_tag.attrs['src'] = f'/static/js/pmtoolkit_ax{axure_version}.js'
        last_src_tag.insert_after(js_tag)

        text = str(soup.prettify()).replace('</link>', '')
        # 添加标题
        text = text.replace('Local Preview', html_title)

        # 将指针移回文件开头
        f.seek(0)

        f.write(text)

        # 截断多余内容（如果新内容比原内容短）
        f.truncate()

    filelist = glob.glob('*.html', root_dir=version_root)
    filelist.append(os.path.join('data', 'document.js'))

    for file in filelist:
        with open(os.path.join(version_root, file), 'r+', encoding='utf8') as f:
            text = f.read()

            # 替换resources、plugins 路径
            text = text.replace('"resources/', f'"/static/AxureRP{axure_version}/resources/')
            text = text.replace('"plugins/', f'"/static/AxureRP{axure_version}/plugins/')

            # 将指针移回文件开头
            f.seek(0)

            f.write(text)

            # 截断多余内容（如果新内容比原内容短）
            f.truncate()


async def change_inject_html_file(version_root: str, old_ax_version: int, new_ax_version: int) -> None:
    """
    TODO 修改Axure 版本后，修改通过def inject_html_file() 注入的静态文件地址
    :param version_root: 版本根目录
    :param old_ax_version: 旧Axure 版本
    :param new_ax_version: 新Axure 版本
    :return: None
    """
    log.error(f'TODO change_inject_html_file -> {old_ax_version} -> {new_ax_version}, {version_root}')
