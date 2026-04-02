import os
import time
import pyautogui
import keyboard
import win32gui
import win32con

def find_wechat_window():
    """查找微信窗口"""
    wechat_window = None
    
    def callback(hwnd, extra):
        nonlocal wechat_window
        window_title = win32gui.GetWindowText(hwnd)
        if "微信" in window_title:
            wechat_window = hwnd
    
    win32gui.EnumWindows(callback, None)
    return wechat_window

def activate_window(hwnd):
    """激活窗口"""
    if hwnd:
        # 显示窗口
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        # 激活窗口
        win32gui.SetForegroundWindow(hwnd)
        return True
    return False

def send_message_to_file_transfer():
    # 查找微信窗口
    print("正在查找微信窗口...")
    wechat_window = find_wechat_window()
    
    if wechat_window:
        print("微信窗口已找到，正在激活...")
        activate_window(wechat_window)
        time.sleep(2)
    else:
        print("未找到微信窗口，尝试其他方法...")
        # 尝试使用Win+数字键（如果微信在任务栏上）
        for i in range(1, 10):
            keyboard.press_and_release(f'win+{i}')
            time.sleep(0.5)
            # 检查当前窗口标题
            try:
                window_title = pyautogui.getActiveWindowTitle()
                if "微信" in window_title:
                    print("微信已激活")
                    break
            except:
                pass
        
        # 等待微信窗口激活
        time.sleep(2)
    
    # 模拟键盘操作：Ctrl+F打开搜索框
    keyboard.press_and_release('ctrl+f')
    time.sleep(0.5)
    
    # 输入"文件传输助手"
    keyboard.write("文件传输助手")
    time.sleep(0.5)
    
    # 按Enter键选择
    keyboard.press_and_release('enter')
    time.sleep(1)
    
    # 输入消息
    message = "你好"
    keyboard.write(message)
    time.sleep(0.5)
    
    # 按Enter键发送消息
    keyboard.press_and_release('enter')
    print(f"消息已发送: {message}")

if __name__ == "__main__":
    # 检查是否安装了必要的库
    try:
        import pyautogui
        import keyboard
        import win32gui
        import win32con
    except ImportError:
        print("正在安装必要的库...")
        os.system("pip install pyautogui keyboard pywin32")
        import pyautogui
        import keyboard
        import win32gui
        import win32con
    
    send_message_to_file_transfer()