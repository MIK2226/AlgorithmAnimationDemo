# 资源路径统一入口：全项目禁止裸相对路径（PyInstaller 头号坑）。
# 开发时资源在仓库根目录；打包成 exe 后 PyInstaller 把资源解压到临时目录
# sys._MEIPASS —— 这个文件把两种情况抹平，其他代码只管调 resource_path()。

import sys
from pathlib import Path


def base_dir() -> Path:
    """资源根目录：exe 里是 _MEIPASS 临时目录，开发时是仓库根目录。"""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    # 本文件在 algo_app/core/ 下，往上两级就是仓库根
    return Path(__file__).resolve().parent.parent.parent


def resource_path(*parts: str) -> str:
    """拼出资源的绝对路径。用法：resource_path("docs", "images", "arch.png")"""
    return str(base_dir().joinpath(*parts))


def writable_dir() -> Path:
    """可写目录：exe 运行时是 exe 所在文件夹（_MEIPASS 是临时的，不能往里写），
    开发时是仓库根目录。error.log 就落在这里。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return base_dir()


def error_log_path() -> str:
    return str(writable_dir() / "error.log")