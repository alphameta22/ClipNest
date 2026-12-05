@echo off
setlocal EnableExtensions DisableDelayedExpansion
chcp 65001 >nul
pushd "%~dp0"
if errorlevel 1 goto directory_error

set "CLIPNEST_PYTHON=%~dp0.venv\Scripts\python.exe"
set "CLIPNEST_PY_ARGS="
if exist "%CLIPNEST_PYTHON%" goto check_python
if exist "%~dp0.venv" goto broken_venv
where py >nul 2>&1
if errorlevel 1 goto find_python
set "CLIPNEST_PYTHON=py"
set "CLIPNEST_PY_ARGS=-3"
goto check_python

:find_python
where python >nul 2>&1
if errorlevel 1 goto python_error
set "CLIPNEST_PYTHON=python"

:check_python
"%CLIPNEST_PYTHON%" %CLIPNEST_PY_ARGS% -c "import sys; sys.exit(0 if sys.version_info >= (3, 13) else 1)" >nul 2>&1
if errorlevel 1 goto python_error
"%CLIPNEST_PYTHON%" %CLIPNEST_PY_ARGS% -c "from PySide6.QtWidgets import QApplication; from PySide6.QtNetwork import QLocalServer" >nul 2>&1
if errorlevel 1 goto dependency_error
if not exist "clipnest\style.qss" goto resource_error
if /i "%~1"=="--debug" goto debug_launch
"%CLIPNEST_PYTHON%" %CLIPNEST_PY_ARGS% -c "import sys; from pathlib import Path; sys.exit(0 if Path(sys.executable).with_name('pythonw.exe').is_file() else 1)" >nul 2>&1
if errorlevel 1 goto pythonw_error
rem Use the selected environment's GUI interpreter without inheriting this console.
"%CLIPNEST_PYTHON%" %CLIPNEST_PY_ARGS% -c "import subprocess, sys; from pathlib import Path; subprocess.Popen([str(Path(sys.executable).with_name('pythonw.exe')), '-m', 'clipnest.main'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)"
if errorlevel 1 goto launch_error
goto launched

:debug_launch
"%CLIPNEST_PYTHON%" %CLIPNEST_PY_ARGS% -m clipnest.main
if errorlevel 1 goto launch_error
:launched
popd
exit /b 0

:broken_venv
echo [错误] 项目 .venv 不完整，找不到 Python。请重新建立项目虚拟环境。
goto setup_help
:python_error
echo [错误] 无法运行 Python 3.13 或更新版本。请安装 Python 3.13 并创建项目虚拟环境。
goto setup_help
:dependency_error
echo [错误] 当前 Python 缺少 PySide6，或 Qt 依赖无法加载。
goto setup_help
:pythonw_error
echo [错误] 当前 Python 环境缺少 pythonw.exe，请修复 Python 或重建 .venv。
echo [Debug] launch.bat --debug
goto failed
:setup_help
echo 请在此项目文件夹打开 PowerShell，按 README 安装环境：
echo   py -3.13 -m venv .venv
echo   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
goto failed
:resource_error
echo [错误] 找不到 clipnest\style.qss。请重新完整解压项目，不要单独移动启动脚本。
goto failed
:launch_error
echo [错误] ClipNest 未能正常运行。请查看上面的错误或弹窗，并参考 README。
echo [Debug] launch.bat --debug
goto failed
:directory_error
echo [错误] 无法打开项目目录。请将完整项目解压到可访问的位置。
pause
exit /b 1
:failed
pause
popd
exit /b 1
