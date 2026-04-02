"""
自动测试微信消息发送
功能：完全自动化测试微信消息发送到"自己，移动"
"""

import os
import time
import pyautogui
import win32gui
import win32con

def find_wechat_window():
    """查找微信窗口"""
    possible_titles = ["微信", "WeChat", "微信测试版"]
    
    for title in possible_titles:
        hwnd = win32gui.FindWindow(None, title)
        if hwnd:
            return hwnd
    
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
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
            try:
                win32gui.SetForegroundWindow(hwnd)
            except Exception as e:
                pass
            import ctypes
            ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)
            time.sleep(0.1)
            ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
            time.sleep(0.1)
            return True
        except Exception as e:
            print(f"激活窗口失败: {e}")
            return False
    return False

def test_auto_wechat_message():
    """自动测试微信消息发送"""
    print("=" * 60)
    print("自动测试微信消息发送")
    print("=" * 60)
    
    # 目标联系人
    contact_name = "自己，移动"
    
    # 1. 查找微信窗口
    wechat_hwnd = find_wechat_window()
    if not wechat_hwnd:
        print("未找到微信窗口，尝试启动微信...")
        os.system("start wechat:")
        time.sleep(8)
        wechat_hwnd = find_wechat_window()
        if not wechat_hwnd:
            print("无法找到或启动微信")
            return False
    
    # 2. 激活微信窗口
    print("激活微信窗口...")
    if not activate_window(wechat_hwnd):
        print("激活窗口失败")
        return False
    time.sleep(2)
    
    # 3. 获取微信窗口的位置和大小
    rect = win32gui.GetWindowRect(wechat_hwnd)
    window_x, window_y, window_width, window_height = rect
    print(f"微信窗口位置: ({window_x}, {window_y}, {window_width}, {window_height})")
    
    # 4. 点击左侧导航栏的"联系人"图标
    print("点击联系人图标...")
    # 计算联系人图标的位置（左侧导航栏的第一个位置）
    # 调整位置：左侧25像素，顶部90像素（更精确的位置）
    contact_icon_x = window_x + 25  # 左侧25像素
    contact_icon_y = window_y + 90  # 顶部90像素
    
    print(f"点击联系人图标位置: ({contact_icon_x}, {contact_icon_y})")
    pyautogui.moveTo(contact_icon_x, contact_icon_y)
    time.sleep(0.5)
    pyautogui.click()
    time.sleep(1.5)  # 增加等待时间，确保联系人列表完全显示
    
    # 5. 点击联系人列表中的搜索框
    print("点击联系人搜索框...")
    # 计算搜索框的位置（联系人列表的顶部）
    # 调整位置：左侧120像素，顶部60像素（更精确的位置）
    search_box_x = window_x + 120  # 左侧120像素
    search_box_y = window_y + 60  # 顶部60像素
    
    print(f"点击搜索框位置: ({search_box_x}, {search_box_y})")
    pyautogui.moveTo(search_box_x, search_box_y)
    time.sleep(0.5)
    pyautogui.click()
    time.sleep(0.5)
    
    # 6. 清空搜索框
    print("清空搜索框...")
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.press('backspace')
    time.sleep(0.2)
    
    # 7. 输入联系人名称
    print(f"输入联系人: {contact_name}")
    pyautogui.typewrite(contact_name, interval=0.1)
    time.sleep(3)  # 等待搜索结果完全显示
    
    # 8. 选择搜索结果
    print("选择搜索结果...")
    # 按向下箭头键选择第一个结果
    pyautogui.press('down')
    time.sleep(0.5)
    # 按Enter确认
    pyautogui.press('enter')
    time.sleep(3)  # 等待切换到聊天窗口
    
    # 9. 确认当前聊天窗口
    print("确认聊天窗口...")
    # 等待窗口稳定
    time.sleep(1)
    
    # 10. 发送测试消息
    print("发送测试消息...")
    test_message = "【自动测试】这条消息应该发送到：自己，移动"
    pyautogui.typewrite(test_message, interval=0.05)
    time.sleep(1)
    pyautogui.press('enter')
    time.sleep(1)
    
    print("✓ 自动测试完成")
    print("请检查微信窗口，确认是否成功打开了'自己，移动'联系人并发送了测试消息")
    print("=" * 60)

if __name__ == "__main__":
    test_auto_wechat_message()
