@echo off
chcp 65001 >nul
title 短信监控转发系统

echo ==========================================
echo    短信监控和转发系统
echo ==========================================
echo.

:: 检查Python是否安装
E:\python\python313\Scripts\python.exe --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python
    echo 可以从 https://www.python.org/downloads/ 下载安装
    pause
    exit /b 1
)

echo [✓] Python已安装

:: 检查必要的库
echo.
echo 检查必要的Python库...

E:\python\python313\Scripts\python.exe -c "import pyautogui" 2>nul
if errorlevel 1 (
    echo [安装] 正在安装 pyautogui...
    E:\python\python313\Scripts\pip.exe install pyautogui -i https://pypi.tuna.tsinghua.edu.cn/simple
)

E:\python\python313\Scripts\python.exe -c "import pywin32" 2>nul
if errorlevel 1 (
    echo [安装] 正在安装 pywin32...
    E:\python\python313\Scripts\pip.exe install pywin32 -i https://pypi.tuna.tsinghua.edu.cn/simple
)

E:\python\python313\Scripts\python.exe -c "import PIL" 2>nul
if errorlevel 1 (
    echo [安装] 正在安装 Pillow...
    E:\python\python313\Scripts\pip.exe install Pillow -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo [✓] 所有依赖库已就绪
echo.

:: 检查ADB
echo 检查ADB连接...
.\platform-tools\adb.exe devices >nul 2>&1
if errorlevel 1 (
    echo [警告] 未检测到ADB，请确保：
    echo   1. 已将 platform-tools 添加到系统环境变量
    echo   2. 手机已连接并开启USB调试
    echo.
    echo 按任意键继续尝试运行...
    pause >nul
) else (
    echo [✓] ADB已就绪
    .\platform-tools\adb.exe devices
)

echo.
echo ==========================================
echo    正在启动短信监控系统...
echo ==========================================
echo.

:: 运行主程序
E:\python\python313\Scripts\python.exe sms_monitor.py

pause
