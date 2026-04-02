"""
获取手机短信并通过微信发送给文件传输助手
使用桌面 sms_monitor.py 的方法和判断逻辑
完全照抄 send_wechat_to_user.py 的方法
"""

import os
import time
import subprocess
import re
from datetime import datetime, timedelta
import win32gui
import win32con
import win32clipboard
import pyautogui

# ADB路径
ADB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'platform-tools', 'adb.exe')

# 平度地区关键词
PINGDU_KEYWORDS = ['平度', '平度市', '平度区']

# 目标发件人号码（山东电力和青岛供电公司）
TARGET_SENDERS = ['106388895598', '10681914105349112605']

# 防止PyAutoGUI失败安全功能
pyautogui.FAILSAFE = True

# 全局标志：是否已经成功选择了文件传输助手
has_selected_file_transfer = False


def run_adb_command(command):
    """
    运行ADB命令
    :param command: 命令字符串
    :return: 命令输出
    """
    full_command = f'{ADB_PATH} {command}'
    print(f"执行命令: {full_command}")
    result = subprocess.run(full_command, shell=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    print(f"命令输出: {result.stdout}")
    if result.stderr:
        print(f"命令错误: {result.stderr}")
    return result.stdout


def get_sms_list():
    """
    获取手机短信列表
    :return: 短信列表，每个短信包含发件人、内容、时间
    """
    # 使用 content://sms 获取短信
    result = run_adb_command('shell content query --uri content://sms/inbox')
    
    # 读取并解析短信
    sms_list = []
    # 前一天日期
    yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    print(f"前一天日期: {yesterday}")
    print(f"目标发件人号码: {TARGET_SENDERS}")
    
    try:
        lines = result.strip().split('\n')
        print(f"共获取到 {len(lines)} 行短信数据")
        
        for line in lines:
            if 'Row' in line:
                # 解析单个短信
                current_sms = {}
                
                # 分割字段
                fields = line.split(', ')
                for field in fields:
                    if '=' in field:
                        key, value = field.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        
                        if key == 'address':
                            current_sms['address'] = value
                        elif key == 'body':
                            current_sms['body'] = value
                        elif key == 'date':
                            # 转换时间戳为可读格式
                            try:
                                timestamp = int(value) / 1000
                                current_sms['date'] = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
                            except:
                                current_sms['date'] = value
                
                # 确保每个短信对象都包含必要的键
                if 'address' not in current_sms:
                    current_sms['address'] = '未知'
                if 'body' not in current_sms:
                    current_sms['body'] = ''
                if 'date' not in current_sms:
                    current_sms['date'] = '未知'
                
                # 打印短信信息，用于调试
                print(f"短信发件人: {current_sms['address']}, 日期: {current_sms['date']}")
                print(f"短信内容: {current_sms['body'][:100]}...")  # 打印前100个字符
                
                # 筛选条件：发件人是目标号码且日期是前一天
                if current_sms['address'] in TARGET_SENDERS and current_sms['date'].startswith(yesterday):
                    sms_list.append(current_sms)
                    print(f"✓ 符合条件，添加到转发列表")
                else:
                    print(f"✗ 不符合条件")
    except Exception as e:
        print(f"解析短信失败: {e}")
    
    return sms_list


def is_pingdu_area(sms_content):
    """
    判断是否是平度地区
    :param sms_content: 短信内容
    :return: 是否是平度地区
    """
    for keyword in PINGDU_KEYWORDS:
        if keyword in sms_content:
            return True
    return False


def should_forward(sms_content):
    """
    判断是否应该转发短信
    条件：
    1. 包含"用户"两个字的：
       - 平度地区：停电次数>=5次转发
       - 其他地区：停电次数>=4次转发
    2. 不包含"用户"两个字的：
       - 不包含"(支线)"的：停电次数>=2次转发
    :param sms_content: 短信内容
    :return: 是否应该转发
    """
    # 检查是否包含"用户"两个字
    has_user = "用户" in sms_content
    
    # 检查是否是平度地区
    is_pingdu = is_pingdu_area(sms_content)
    
    # 检查是否包含"(支线)"
    has_zhixian = "(支线)" in sms_content
    
    # 提取停电发生次数
    match = re.search(r'已发生(\d+)次停电', sms_content)
    if match:
        occurrence_count = int(match.group(1))
    else:
        occurrence_count = 0
    
    # 打印判断过程，用于调试
    print(f"短信内容: {sms_content}")
    print(f"是否包含用户: {has_user}")
    print(f"是否是平度地区: {is_pingdu}")
    print(f"是否包含支线: {has_zhixian}")
    print(f"停电发生次数: {occurrence_count}")
    
    # 根据条件判断
    if has_user:
        # 包含"用户"的情况
        if is_pingdu:
            # 平度地区：停电次数>=5
            if occurrence_count >= 5:
                print(f"✓ 符合条件：包含'用户'、平度地区、停电次数({occurrence_count})>=5")
                return True
            else:
                print(f"✗ 不符合条件：包含'用户'、平度地区，但停电次数({occurrence_count})<5")
                return False
        else:
            # 其他地区：停电次数>=4
            if occurrence_count >= 4:
                print(f"✓ 符合条件：包含'用户'、其他地区、停电次数({occurrence_count})>=4")
                return True
            else:
                print(f"✗ 不符合条件：包含'用户'、其他地区，但停电次数({occurrence_count})<4")
                return False
    else:
        # 不包含"用户"的情况
        if not has_zhixian:
            # 不包含"(支线)"的：停电次数>=2
            if occurrence_count >= 2:
                print(f"✓ 符合条件：不包含'用户'、不包含支线、停电次数({occurrence_count})>=2")
                return True
            else:
                print(f"✗ 不符合条件：不包含'用户'、不包含支线，但停电次数({occurrence_count})<2")
                return False
        else:
            # 包含"(支线)"的：不转发
            print(f"✗ 不符合条件：不包含'用户'，但包含支线")
            return False


def find_wechat_window():
    """查找微信主窗口"""
    # 尝试多种可能的窗口标题
    possible_titles = ["微信", "WeChat", "微信测试版"]
    
    for title in possible_titles:
        hwnd = win32gui.FindWindow(None, title)
        if hwnd:
            return hwnd
    
    # 如果直接查找失败，尝试枚举所有窗口
    def callback(hwnd, extra):
        window_title = win32gui.GetWindowText(hwnd)
        if "微信" in window_title or "WeChat" in window_title:
            extra.append(hwnd)
    
    hwnd_list = []
    win32gui.EnumWindows(callback, hwnd_list)
    
    return hwnd_list[0] if hwnd_list else None


def activate_window(hwnd):
    """激活窗口"""
    if hwnd:
        try:
            # 方法1: 恢复窗口
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            
            # 方法2: 显示窗口
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
            
            # 方法3: 设置为前台窗口
            try:
                win32gui.SetForegroundWindow(hwnd)
            except Exception as e:
                print(f"SetForegroundWindow失败: {e}")
                # 尝试其他方法
                try:
                    # 使用SetWindowPos
                    win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0, 
                                        win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
                    time.sleep(0.1)
                    win32gui.SetWindowPos(hwnd, win32con.HWND_NOTOPMOST, 0, 0, 0, 0, 
                                        win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
                except Exception as e2:
                    print(f"SetWindowPos失败: {e2}")
            
            # 方法4: 模拟Alt键来获取焦点
            import ctypes
            ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)  # Alt键按下
            time.sleep(0.1)
            ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)  # Alt键释放
            time.sleep(0.1)
            
            return True
        except Exception as e:
            print(f"激活窗口失败: {e}")
            return False
    return False


def copy_text_to_clipboard(text):
    """将文本复制到剪贴板"""
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT, text)
    win32clipboard.CloseClipboard()


def send_text_message(message):
    """发送文本消息"""
    # 复制消息到剪贴板
    copy_text_to_clipboard(message)
    time.sleep(0.3)
    
    # 粘贴消息
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(0.5)
    
    # 发送
    pyautogui.press('enter')
    time.sleep(0.5)


def send_to_wechat(contact_name, message):
    """
    发送消息给指定的微信用户
    完全照抄 send_wechat_to_user.py 的方法
    
    :param contact_name: 联系人名称（微信号或昵称）
    :param message: 要发送的消息
    :return: 是否成功
    """
    global has_selected_file_transfer
    try:
        print(f"准备发送消息给: {contact_name}")
        
        # 1. 查找微信窗口
        wechat_hwnd = find_wechat_window()
        
        if not wechat_hwnd:
            print("未找到微信窗口，尝试启动微信...")
            # 尝试启动微信
            os.system("start wechat:")
            time.sleep(8)
            wechat_hwnd = find_wechat_window()
            
            if not wechat_hwnd:
                print("无法找到或启动微信")
                return False
        
        # 2. 激活微信窗口
        print("激活微信窗口...")
        activate_window(wechat_hwnd)
        time.sleep(2)
        
        # 如果还没有选择文件传输助手，才进行搜索
        if not has_selected_file_transfer:
            # 3. 获取微信窗口的位置
            rect = win32gui.GetWindowRect(wechat_hwnd)
            window_x, window_y, window_width, window_height = rect
            print(f"微信窗口位置: ({window_x}, {window_y})")
            
            # 4. 点击微信窗口的搜索框（顶部搜索框）
            print("点击微信搜索框...")
            # 计算搜索框的位置（顶部搜索框）
            # 从测试中验证的位置：左侧180像素，顶部47像素
            search_box_x = window_x + 180  # 左侧180像素
            search_box_y = window_y + 47   # 顶部47像素
            
            print(f"点击搜索框位置: ({search_box_x}, {search_box_y})")
            # 移动鼠标到搜索框位置（慢动作）
            pyautogui.moveTo(search_box_x, search_box_y, duration=1)
            time.sleep(2)
            # 点击搜索框（单击激活）
            pyautogui.click()
            time.sleep(3)  # 等待搜索框激活
            
            # 确保搜索框获得焦点：再次点击
            print("再次点击搜索框确保获得焦点...")
            pyautogui.click()
            time.sleep(2)
            
            # 5. 输入联系人名称
            print(f"输入联系人: {contact_name}")
            # 使用复制粘贴的方法输入
            print("   使用复制粘贴输入...")
            # 将联系人名称复制到剪贴板
            copy_text_to_clipboard(contact_name)
            time.sleep(1)
            # 粘贴到搜索框
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(3)
            
            # 验证是否输入成功
            print("   输入完成，等待搜索结果...")
            time.sleep(5)  # 等待搜索结果完全显示
            
            # 7. 选择搜索结果（按多次向下箭头键，跳过所有网络搜索结果和功能标题，再按Enter键）
            print("选择搜索结果 (多次向下箭头 + Enter)...")
            # 按多次向下箭头键，跳过所有网络搜索结果和功能标题，选择功能下面的文件传输助手
            pyautogui.press('down')
            time.sleep(0.2)
            pyautogui.press('down')
            time.sleep(0.2)
            pyautogui.press('down')
            time.sleep(0.2)
            pyautogui.press('down')
            time.sleep(0.2)
            pyautogui.press('down')
            time.sleep(0.2)
            pyautogui.press('down')
            time.sleep(0.2)
            pyautogui.press('down')
            time.sleep(0.5)
            pyautogui.press('enter')
            time.sleep(2)  # 等待切换到聊天窗口
            
            # 标记已经选择了文件传输助手
            has_selected_file_transfer = True
            print("✓ 已选择文件传输助手")
        else:
            print("✓ 已在文件传输助手聊天窗口，直接发送消息")
        
        # 8. 发送消息
        print("发送消息...")
        send_text_message(message)
        
        print(f"✓ 消息发送成功")
        return True
        
    except Exception as e:
        print(f"发送消息时出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """
    主函数
    """
    global has_selected_file_transfer
    # 重置标志，每次运行程序时重新选择文件传输助手
    has_selected_file_transfer = False
    
    print("=" * 60)
    print("获取手机短信并通过微信发送给文件传输助手")
    print("=" * 60)
    
    # 连接手机
    print("连接手机...")
    run_adb_command('devices')
    
    # 获取短信列表
    print("获取短信列表...")
    sms_list = get_sms_list()
    print(f"共获取到 {len(sms_list)} 条符合条件的短信")
    
    # 筛选并转发短信
    print("筛选并转发短信...")
    forwarded_count = 0
    
    for sms in sms_list:
        if should_forward(sms['body']):
            # 构建转发内容
            forward_content = f"【短信转发】\n发件人: {sms['address']}\n时间: {sms['date']}\n内容: {sms['body']}"
            
            # 发送到微信文件传输助手
            if send_to_wechat("文件传输助手", forward_content):
                forwarded_count += 1
            
            # 避免发送过快
            time.sleep(2)
    
    print("=" * 60)
    print("任务完成！")
    print(f"共转发 {forwarded_count} 条短信到文件传输助手")
    print("=" * 60)


if __name__ == "__main__":
    main()
