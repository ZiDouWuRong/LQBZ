@echo off
setlocal enabledelayedexpansion

rem 启动短信转发服务器
echo 正在启动短信转发服务器...
echo.

rem 检查Python是否安装
echo 检查Python安装...
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误：未找到Python。请确保Python已安装并添加到系统PATH中。
    echo 按任意键退出...
    pause >nul
    exit /b 1
)
echo Python检查成功。
echo.

rem 检查脚本文件是否存在
echo 检查脚本文件...
set "SCRIPT_PATH=E:\xuxia\Documents\jiancexm\JCXM\sms_server.py"
if not exist "%SCRIPT_PATH%" (
    echo 错误：未找到sms_server.py文件。
    echo 脚本路径：%SCRIPT_PATH%
    echo 请检查文件路径是否正确。
    echo 按任意键退出...
    pause >nul
    exit /b 1
)
echo 脚本文件检查成功。
echo.

rem 启动服务器
echo 启动服务器...
echo 服务器路径：%SCRIPT_PATH%
echo.
echo 执行命令：python "%SCRIPT_PATH%"
echo.

rem 执行服务器脚本
python "%SCRIPT_PATH%"

rem 捕获错误码
set "ERROR_CODE=%errorlevel%"

rem 如果服务器意外退出，显示错误信息
if %ERROR_CODE% neq 0 (
    echo.
    echo 服务器启动失败，错误码：%ERROR_CODE%
    echo 请检查错误信息。
) else (
    echo.
    echo 服务器启动成功！
)

echo.
echo 按任意键退出...
pause >nul