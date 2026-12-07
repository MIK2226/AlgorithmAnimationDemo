@echo off
rem 双击本文件即可运行程序（源码方式），需要先装好 Python 并勾选 Add to PATH
chcp 65001 >nul
cd /d "%~dp0"
python -m algo_app
if errorlevel 1 (
    echo.
    echo 程序启动失败：请确认已安装 Python 3.12 以上版本，且安装时勾选了 Add python.exe to PATH
    pause
)