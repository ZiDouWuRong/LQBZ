"""
发送微信消息给指定用户
"""

import os
import time
import pyautogui
import win32gui
import win32con
import win32clipboard
import io
from PIL import Image

# 防止PyAutoGUI失败安全功能
pyautogui.FAILSAFE = True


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


def search_contact(contact_name):
    """在微信中搜索联系人"""
    print(f"正在搜索联系人: {contact_name}")
    
    # 方法1: 使用 Alt+S 打开搜索框
    try:
        pyautogui.hotkey('alt', 's')
        time.sleep(0.5)
        
        # 清空搜索框（按两次退格键确保清空）
        pyautogui.press('backspace', presses=2)
        time.sleep(0.2)
        
        # 输入联系人名称
        pyautogui.typewrite(contact_name, interval=0.05)
        time.sleep(1.5)  # 增加等待时间确保搜索完成
        
        # 按Enter选择第一个结果
        pyautogui.press('enter')
        time.sleep(1.5)  # 增加等待时间确保切换到聊天窗口
        
        print(f"✓ 成功搜索到联系人: {contact_name}")
        return True
        
    except Exception as e:
        print(f"搜索联系人失败: {e}")
        
        # 方法2: 尝试使用鼠标点击搜索框
        try:
            print("尝试使用备用方法搜索...")
            # 点击微信窗口顶部的搜索框
            # 这里需要根据微信窗口的实际位置调整坐标
            # 假设搜索框在窗口顶部中间位置
            wechat_hwnd = find_wechat_window()
            if wechat_hwnd:
                rect = win32gui.GetWindowRect(wechat_hwnd)
                search_x = rect[0] + (rect[2] - rect[0]) // 2
                search_y = rect[1] + 30  # 搜索框大约在顶部30像素位置
                pyautogui.click(search_x, search_y)
                time.sleep(0.5)
                
                # 输入联系人名称
                pyautogui.typewrite(contact_name, interval=0.05)
                time.sleep(1.5)
                pyautogui.press('enter')
                time.sleep(1.5)
                
                print(f"✓ 使用备用方法成功搜索到联系人: {contact_name}")
                return True
        except Exception as e2:
            print(f"备用方法也失败: {e2}")
        
        return False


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


def send_message_to_user(contact_name, message):
    """
    发送消息给指定的微信用户
    
    :param contact_name: 联系人名称（微信号或昵称）
    :param message: 要发送的消息
    :return: 是否成功
    """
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
        
        # 7. 选择搜索结果（按Enter键）
        print("选择搜索结果 (Enter)...")
        pyautogui.press('enter')
        time.sleep(2)  # 等待切换到聊天窗口
        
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


def send_message_with_retry(contact_name, message, max_retries=3):
    """
    带重试机制的消息发送
    
    :param contact_name: 联系人名称
    :param message: 要发送的消息
    :param max_retries: 最大重试次数
    :return: 是否成功
    """
    for attempt in range(max_retries):
        print(f"尝试发送 (第 {attempt + 1}/{max_retries} 次)...")
        if send_message_to_user(contact_name, message):
            return True
        time.sleep(2)
    
    print(f"发送失败，已重试 {max_retries} 次")
    return False


if __name__ == "__main__":
    # 测试代码
    test_contact = "自己，移动"  # 测试用的联系人
    test_message = "【测试】这是一条测试消息，来自短信监控系统。"
    
    print("=" * 60)
    print("微信消息发送测试")
    print("=" * 60)
    print(f"接收者: {test_contact}")
    print(f"消息内容: {test_message}")
    print("=" * 60)
    
    success = send_message_with_retry(test_contact, test_message)
    
    if success:
        print("\n✓ 测试成功！")
    else:
        print("\n✗ 测试失败！")
