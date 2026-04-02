@echo off

rem 启动短信转发服务器
echo 正在启动短信转发服务器...

rem 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误：未找到Python。请确保Python已安装并添加到系统PATH中。
    pause
    exit /b 1
)

rem 启动服务器
E:\python\python313\Scripts\python.exe "E:\xuxia\Documents\jiancexm\JCXM\sms_server.py"

rem 如果服务器意外退出，显示错误信息
if %errorlevel% neq 0 (
    echo 服务器启动失败，请检查错误信息。
    pause
    exit /b %errorlevel%
)
