import win32gui
import pyautogui
from PIL import ImageGrab, Image
import time
import os
from datetime import datetime, date
import subprocess
import win32clipboard
import io
import glob

def find_window_by_title(title_keyword):
    """
    通过标题关键词查找窗口
    :param title_keyword: 标题关键词
    :return: 窗口句柄和窗口矩形区域
    """
    hwnd_list = []
    
    def callback(hwnd, extra):
        if win32gui.IsWindowVisible(hwnd):
            window_title = win32gui.GetWindowText(hwnd)
            if title_keyword in window_title:
                hwnd_list.append((hwnd, window_title))
        return True
    
    win32gui.EnumWindows(callback, None)
    
    if hwnd_list:
        # 返回第一个匹配的窗口
        hwnd, title = hwnd_list[0]
        rect = win32gui.GetWindowRect(hwnd)
        print(f"找到窗口: {title}")
        print(f"窗口位置: {rect}")
        return hwnd, rect
    else:
        print(f"未找到包含 '{title_keyword}' 的窗口")
        return None, None

def capture_window(rect):
    """
    截取指定区域的屏幕
    :param rect: 窗口矩形区域 (left, top, right, bottom)
    :return: PIL Image对象
    """
    left, top, right, bottom = rect
    screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
    return screenshot

def save_screenshot(image, window_title, directory=r"E:\xuxia\Documents\jiancexm\JCXM"):
    """
    保存截图到指定目录
    :param image: PIL Image对象
    :param window_title: 窗口标题，用于生成文件名
    :param directory: 保存目录
    :return: 保存的文件路径
    """
    if not os.path.exists(directory):
        os.makedirs(directory)
    
    # 根据窗口标题生成文件名前缀
    if "企盼提醒小管家" in window_title:
        prefix = "qitan_chat"
    elif "杨晓婷" in window_title:
        prefix = "yangxiaoting_chat"
    else:
        # 其他窗口使用默认前缀
        prefix = "window_chat"
    
    # 生成带时间戳的文件名（精确到秒）
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{prefix}_{current_time}.png"
    file_path = os.path.join(directory, filename)
    
    image.save(file_path)
    print(f"截图已保存到: {file_path}")
    return file_path

def copy_image_to_clipboard(image_path):
    """
    将图片复制到剪贴板
    :param image_path: 图片文件路径
    """
    # 打开图片
    image = Image.open(image_path)
    
    # 创建一个内存中的字节流
    output = io.BytesIO()
    image.convert('RGB').save(output, 'BMP')
    data = output.getvalue()[14:]  # 移除BMP文件头
    output.close()
    
    # 使用Windows API将图片放入剪贴板
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
    win32clipboard.CloseClipboard()
    print("图片已复制到剪贴板")

def delete_old_photos(directory=r"E:\xuxia\Documents\jiancexm\JCXM"):
    """
    删除今天以前的所有照片
    :param directory: 照片所在目录
    :return: 删除的文件列表
    """
    deleted_files = []
    today = date.today()
    today_str = today.strftime('%Y%m%d')
    
    print(f"\n删除今天({today_str})以前的所有照片...")
    
    # 获取所有图片文件
    image_patterns = ['*.png', '*.jpg', '*.jpeg', '*.gif', '*.bmp']
    all_images = []
    for pattern in image_patterns:
        all_images.extend(glob.glob(os.path.join(directory, pattern)))
    
    for image_path in all_images:
        try:
            # 从文件名中提取日期
            filename = os.path.basename(image_path)
            # 尝试从文件名中提取日期 (格式: yangxiaoting_chat_YYYYMMDD_HHMMSS.png)
            if '_' in filename:
                parts = filename.split('_')
                for part in parts:
                    if len(part) == 8 and part.isdigit():  # YYYYMMDD 格式
                        file_date_str = part
                        if file_date_str != today_str:
                            # 不是今天的文件，删除
                            os.remove(image_path)
                            deleted_files.append(filename)
                            print(f"  已删除: {filename}")
                        break
        except Exception as e:
            print(f"  处理文件 {filename} 时出错: {e}")
    
    print(f"共删除 {len(deleted_files)} 个旧照片")
    return deleted_files

def get_today_photos(directory=r"E:\xuxia\Documents\jiancexm\JCXM"):
    """
    获取今天的所有照片
    :param directory: 照片所在目录
    :return: 今天的照片文件路径列表
    """
    today_photos = []
    today = date.today()
    today_str = today.strftime('%Y%m%d')
    
    print(f"\n查找今天({today_str})的所有照片...")
    
    # 获取所有图片文件
    image_patterns = ['*.png', '*.jpg', '*.jpeg', '*.gif', '*.bmp']
    all_images = []
    for pattern in image_patterns:
        all_images.extend(glob.glob(os.path.join(directory, pattern)))
    
    for image_path in all_images:
        try:
            filename = os.path.basename(image_path)
            # 尝试从文件名中提取日期
            if '_' in filename:
                parts = filename.split('_')
                for part in parts:
                    if len(part) == 8 and part.isdigit():  # YYYYMMDD 格式
                        if part == today_str:
                            today_photos.append(image_path)
                            print(f"  找到: {filename}")
                        break
        except Exception as e:
            pass
    
    print(f"共找到 {len(today_photos)} 个今天的照片")
    return today_photos

def send_image_to_wechat(image_path, wechat_hwnd):
    """
    发送单张图片到微信
    :param image_path: 图片路径
    :param wechat_hwnd: 微信窗口句柄
    :return: 是否成功
    """
    try:
        filename = os.path.basename(image_path)
        print(f"\n  发送: {filename}")
        
        # 复制图片到剪贴板
        copy_image_to_clipboard(image_path)
        time.sleep(1)
        
        # 激活微信窗口
        win32gui.SetForegroundWindow(wechat_hwnd)
        time.sleep(1)
        
        # 点击输入框
        rect = win32gui.GetWindowRect(wechat_hwnd)
        left, top, right, bottom = rect
        width = right - left
        height = bottom - top
        
        input_x = left + width // 2
        input_y = top + height - 80
        pyautogui.click(input_x, input_y)
        time.sleep(0.5)
        
        # 粘贴图片
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(2)
        
        # 发送
        pyautogui.press('enter')
        time.sleep(2)
        
        print(f"  ✓ 发送成功: {filename}")
        return True
        
    except Exception as e:
        print(f"  ✗ 发送失败: {filename}, 错误: {e}")
        return False

def send_photos_to_wechat(photo_paths, chat_name="文件传输助手"):
    """
    将照片发送到微信指定聊天
    :param photo_paths: 照片文件路径列表
    :param chat_name: 聊天对象名称
    :return: 成功发送的数量
    """
    if not photo_paths:
        print("没有照片需要发送")
        return 0
    
    try:
        print(f"\n开始发送 {len(photo_paths)} 张照片到 {chat_name}...")
        
        # 1. 查找微信窗口
        wechat_hwnd = win32gui.FindWindow(None, "微信")
        if not wechat_hwnd:
            print("微信未打开，正在启动微信...")
            subprocess.Popen('start wechat:', shell=True)
            time.sleep(8)
            wechat_hwnd = win32gui.FindWindow(None, "微信")
        
        if not wechat_hwnd:
            print("无法找到或启动微信")
            return 0
        
        # 2. 激活微信窗口
        print("激活微信窗口...")
        win32gui.SetForegroundWindow(wechat_hwnd)
        time.sleep(3)
        
        # 3. 搜索聊天对象
        print(f"搜索 {chat_name}...")
        pyautogui.hotkey('alt', 's')
        time.sleep(2)
        pyautogui.typewrite(chat_name, interval=0.01)
        time.sleep(2)
        pyautogui.press('enter')
        time.sleep(3)
        
        # 4. 逐张发送照片
        success_count = 0
        for photo_path in photo_paths:
            if send_image_to_wechat(photo_path, wechat_hwnd):
                success_count += 1
            time.sleep(1)  # 每张照片之间间隔1秒
        
        print(f"\n发送完成: {success_count}/{len(photo_paths)} 张照片发送成功")
        return success_count
        
    except Exception as e:
        print(f"发送过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 0

def main():
    """
    主函数：
    1. 找到杨晓婷的聊天窗口并截图
    2. 删除今天以前的所有照片
    3. 将今天的所有照片发送给文件传输助手
    """
    print("=" * 60)
    print("开始执行任务")
    print("=" * 60)
    
    directory = r"E:\xuxia\Documents\jiancexm\JCXM"
    
    # 1. 截图企盼提醒小管家的窗口
    print("\n【步骤1】截图企盼提醒小管家的窗口...")
    hwnd, rect = find_window_by_title("企盼提醒小管家")
    
    if hwnd:
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(1)
        screenshot = capture_window(rect)
        # 获取窗口标题
        window_title = win32gui.GetWindowText(hwnd)
        saved_path = save_screenshot(screenshot, window_title, directory)
        print(f"✓ 截图已保存: {os.path.basename(saved_path)}")
    else:
        print("✗ 未找到企盼提醒小管家的窗口，跳过截图")
    
    # 2. 删除今天以前的所有照片
    print("\n【步骤2】删除今天以前的所有照片...")
    deleted_files = delete_old_photos(directory)
    print(f"✓ 已删除 {len(deleted_files)} 个旧照片")
    
    # 3. 获取今天的所有照片
    print("\n【步骤3】获取今天的所有照片...")
    today_photos = get_today_photos(directory)
    
    # 4. 发送今天的所有照片到文件传输助手
    print("\n【步骤4】发送今天的所有照片到文件传输助手...")
    if today_photos:
        success_count = send_photos_to_wechat(today_photos, "文件传输助手")
        
        print("\n" + "=" * 60)
        print("任务完成！")
        print(f"- 今天照片数量: {len(today_photos)}")
        print(f"- 成功发送: {success_count}")
        print(f"- 删除旧照片: {len(deleted_files)}")
        print("=" * 60)
    else:
        print("\n今天没有照片需要发送")

if __name__ == "__main__":
    main()
