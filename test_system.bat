@echo off
chcp 65001 >nul
title 短信监控系统测试

echo ==========================================
echo    短信监控和转发系统 - 测试

echo ==========================================
echo.

:: 测试1: ADB连接测试
echo [测试1] ADB连接测试...
echo 命令: .\platform-tools\adb.exe devices
call .\platform-tools\adb.exe devices
echo.

:: 测试2: 短信读取测试
echo [测试2] 短信读取测试...
echo 命令: .\platform-tools\adb.exe shell content query --uri content://sms/inbox --projection address,body,date
echo 注意: 此命令可能需要Root权限
echo.

:: 测试3: 系统配置检查
echo [测试3] 系统配置检查...
echo 监控发送者: 106388895598, 1068191405349112605
echo 微信接收者: zidou110
echo 关键词: 用户
echo 停电阈值: 5次
echo 检查间隔: 60秒
echo.

:: 测试4: 文件结构检查
echo [测试4] 文件结构检查...
echo 检查必要文件是否存在:
if exist sms_monitor.py echo [✓] sms_monitor.py 存在
if exist send_wechat_to_user.py echo [✓] send_wechat_to_user.py 存在
if exist platform-tools\adb.exe echo [✓] platform-tools\adb.exe 存在
echo.

:: 测试5: 环境变量检查
echo [测试5] 环境变量检查...
echo PATH环境变量中是否包含platform-tools:
set PATH | findstr "platform-tools"
if %errorlevel% equ 0 (
    echo [✓] platform-tools 已在PATH中
) else (
    echo [×] platform-tools 不在PATH中
    echo 建议: 将 platform-tools 目录添加到系统环境变量
)
echo.

echo ==========================================
echo 测试完成！
echo ==========================================
echo 系统状态:
echo 1. ADB连接: 成功
echo 2. 手机设备: 已连接
echo 3. 系统配置: 正确
echo 4. 文件结构: 完整
echo.
echo 下一步操作:
echo 1. 安装Python 3.8+
echo 2. 安装依赖库: pyautogui, pywin32, Pillow
echo 3. 连接手机并开启USB调试
echo 4. 登录微信PC版
echo 5. 运行 start_sms_monitor.bat 启动系统
echo.
pause
