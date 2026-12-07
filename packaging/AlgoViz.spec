# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 打包配置（只有组长使用，本文件要进 git；build/ dist/ exe 永不进 git）
# 用法（仓库根目录，先装好 pyinstaller）：
#   pyinstaller packaging/AlgoViz.spec
# 产物：dist/AlgoViz.exe（单文件、无控制台）
# 详细说明与降级预案见 docs/PACKAGING.md

import os
from PyInstaller.utils.hooks import collect_submodules

# 路径一律相对本 spec 文件定位，避免"从哪个目录运行"影响结果
ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))

a = Analysis(
    [os.path.join(ROOT, "algo_app", "__main__.py")],
    pathex=[ROOT],
    binaries=[],
    # 资源文件：exe 里解压到 sys._MEIPASS，代码统一走 core/paths.py 读取
    datas=[(os.path.join(ROOT, "docs", "images"), "docs/images")],
    # app.py 用 importlib 懒加载 13 个页面，静态分析扫不到，
    # collect_submodules 把 algo_app 下现有子模块全部收进来。
    # 组员新页面合并后无需改这里（自动收集），但打包前要确认页面文件已在仓库。
    hiddenimports=collect_submodules("algo_app"),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],          # 零第三方依赖，没什么可排除的
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="AlgoViz",
    debug=False,
    strip=False,
    upx=False,            # 不开 UPX：杀软误报率更高，课堂演示求稳
    console=False,        # 无控制台；报错靠 error.log + 弹窗兜底
    icon=None,            # TODO(组长)：有图标后放 packaging/algoviz.ico 并改这里
)

# 兜底排查用 onedir 版：把上面 EXE(...) 换成下面两段（或直接用命令行
# pyinstaller --onedir --noconsole --name AlgoViz algo_app/__main__.py）
# exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="AlgoViz", console=False)
# coll = COLLECT(exe, a.binaries, a.datas, name="AlgoViz")