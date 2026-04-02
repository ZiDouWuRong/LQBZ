"""
视觉识别测试微信消息发送
功能：使用视觉识别的方法测试微信消息发送到"自己，移动"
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
                time.sleep(2)
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
            time.sleep(2)
            # 多次尝试激活窗口
            for i in range(3):
                try:
                    win32gui.SetForegroundWindow(hwnd)
                    time.sleep(1)
                    break
                except Exception as e:
                    time.sleep(1)
                    pass
            # 使用Alt键获取系统焦点
            import ctypes
            ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)
            time.sleep(0.5)
            ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
            time.sleep(0.5)
            return True
        except Exception as e:
            return False
    return False

def test_wechat_visual():
    """视觉识别测试微信消息发送"""
    print("=" * 60)
    print("视觉识别测试微信消息发送")
    print("=" * 60)
    
    # 目标联系人
    contact_name = "自己，移动"
    # 测试消息
    test_message = "【视觉测试】这是一条测试消息，验证微信消息发送功能是否正常。"
    
    # 1. 查找微信窗口
    print("1. 查找微信窗口...")
    wechat_hwnd = find_wechat_window()
    if not wechat_hwnd:
        print("未找到微信窗口，尝试启动微信...")
        os.system("start wechat:")
        time.sleep(10)
        wechat_hwnd = find_wechat_window()
        if not wechat_hwnd:
            print("无法找到或启动微信")
            return False
    
    # 2. 激活微信窗口
    print("2. 激活微信窗口...")
    if not activate_window(wechat_hwnd):
        print("激活窗口失败")
        return False
    time.sleep(3)
    
    # 3. 获取微信窗口的位置
    rect = win32gui.GetWindowRect(wechat_hwnd)
    window_x, window_y, window_width, window_height = rect
    print(f"3. 微信窗口位置: ({window_x}, {window_y}, {window_width}, {window_height})")
    
    # 4. 点击微信窗口的搜索框（顶部搜索框）
    print("4. 点击微信搜索框...")
    # 计算搜索框的位置（顶部搜索框）
    # 调整位置：左侧150像素，顶部35像素
    search_box_x = window_x + 150  # 左侧150像素
    search_box_y = window_y + 35   # 顶部35像素
    
    print(f"   点击搜索框位置: ({search_box_x}, {search_box_y})")
    
    # 移动鼠标到搜索框位置
    print("   移动鼠标到搜索框位置...")
    pyautogui.moveTo(search_box_x, search_box_y, duration=1)  # 慢动作移动
    time.sleep(2)
    
    # 点击搜索框
    print("   点击搜索框...")
    pyautogui.click()
    time.sleep(2)
    
    # 5. 清空搜索框
    print("5. 清空搜索框...")
    # 先按Delete键清空
    pyautogui.press('delete', presses=10)
    time.sleep(1)
    # 再按Backspace键清空
    pyautogui.press('backspace', presses=10)
    time.sleep(2)
    
    # 6. 输入联系人名称
    print(f"6. 输入联系人: {contact_name}")
    # 逐个字符输入，慢动作
    for char in contact_name:
        print(f"   输入字符: '{char}'")
        pyautogui.typewrite(char)
        time.sleep(1)
    time.sleep(4)  # 等待搜索结果完全显示
    
    # 7. 选择搜索结果（点击搜索结果）
    print("7. 选择搜索结果...")
    # 计算搜索结果的位置（搜索框下方）
    result_x = search_box_x
    result_y = search_box_y + 45  # 搜索结果在搜索框下方45像素
    print(f"   点击搜索结果位置: ({result_x}, {result_y})")
    
    # 移动鼠标到搜索结果位置
    pyautogui.moveTo(result_x, result_y, duration=1)  # 慢动作移动
    time.sleep(2)
    
    # 点击搜索结果
    pyautogui.click()
    time.sleep(3)  # 等待切换到聊天窗口
    
    # 8. 发送测试消息
    print("8. 发送测试消息...")
    # 逐个字符输入消息，慢动作
    for char in test_message:
        pyautogui.typewrite(char)
        time.sleep(0.1)
    time.sleep(2)
    
    # 按Enter键发送消息
    pyautogui.press('enter')
    time.sleep(2)
    
    print("\n✓ 视觉测试完成")
    print("请检查微信窗口，确认是否成功打开了'自己，移动'联系人并发送了测试消息")
    print("=" * 60)

if __name__ == "__main__":
    test_wechat_visual()
