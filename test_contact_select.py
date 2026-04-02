"""
测试联系人选择功能
功能：更精确地测试微信联系人选择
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

def test_contact_select():
    """测试联系人选择"""
    print("=" * 60)
    print("测试联系人选择功能")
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
    
    # 3. 打开微信的搜索框（使用Ctrl+F，这是微信的标准搜索快捷键）
    print("打开搜索框...")
    pyautogui.hotkey('ctrl', 'f')
    time.sleep(0.5)
    
    # 4. 清空搜索框
    print("清空搜索框...")
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.press('backspace')
    time.sleep(0.2)
    
    # 5. 输入联系人名称
    print(f"输入联系人: {contact_name}")
    pyautogui.typewrite(contact_name, interval=0.1)
    time.sleep(3)  # 等待搜索结果完全显示
    
    # 6. 选择搜索结果
    print("选择搜索结果...")
    # 按向下箭头键选择第一个结果
    pyautogui.press('down')
    time.sleep(0.5)
    # 按Enter确认
    pyautogui.press('enter')
    time.sleep(3)  # 等待切换到聊天窗口
    
    # 7. 确认当前聊天窗口
    print("确认聊天窗口...")
    # 等待窗口稳定
    time.sleep(1)
    
    # 8. 发送测试消息
    print("发送测试消息...")
    test_message = "【测试】联系人选择测试消息"
    pyautogui.typewrite(test_message, interval=0.05)
    time.sleep(1)
    pyautogui.press('enter')
    time.sleep(1)
    
    print("✓ 联系人选择测试完成")
    print("请检查微信窗口，确认是否成功打开了'自己，移动'联系人并发送了测试消息")
    print("=" * 60)

if __name__ == "__main__":
    test_contact_select()
