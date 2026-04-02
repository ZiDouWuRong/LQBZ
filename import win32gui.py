import win32gui
import pyautogui
from PIL import ImageGrab, Image
import time
import os
import subprocess
from datetime import datetime, timedelta

class WindowCapture:
    def __init__(self, window_title=None, window_position=None):
        """
        初始化窗口捕获类
        :param window_title: 窗口标题，如果为None则使用window_position
        :param window_position: 窗口位置 (left, top, right, bottom)，如果为None则使用window_title
        """
        self.window_title = window_title
        self.window_position = window_position
        self.hwnd = None
        self.window_rect = None
        self.initialize_window()
    
    def initialize_window(self):
        """
        初始化窗口句柄和位置
        """
        if self.window_title:
            # 通过窗口标题获取句柄
            self.hwnd = win32gui.FindWindow(None, self.window_title)
            if self.hwnd:
                self.window_rect = win32gui.GetWindowRect(self.hwnd)
                print(f"找到窗口: {self.window_title}")
                print(f"窗口位置: {self.window_rect}")
            else:
                print(f"未找到窗口: {self.window_title}")
        elif self.window_position:
            # 使用指定的窗口位置
            self.window_rect = self.window_position
            print(f"使用指定的窗口位置: {self.window_rect}")
        else:
            print("请提供窗口标题或窗口位置")
    
    def get_window_content(self):
        """
        获取窗口当前可见内容
        :return: PIL Image对象
        """
        if not self.window_rect:
            print("窗口未初始化")
            return None
        
        left, top, right, bottom = self.window_rect
        screenshot = ImageGrab.grab(bbox=(left, top, right, bottom))
        return screenshot
    
    def capture_scrolling_content(self, scroll_pause=0.5, max_scrolls=50):
        """
        捕获窗口滚动内容
        :param scroll_pause: 每次滚动后的暂停时间（秒）
        :param max_scrolls: 最大滚动次数
        :return: 拼接后的完整图像
        """
        if not self.window_rect:
            print("窗口未初始化")
            return None
        
        left, top, right, bottom = self.window_rect
        window_width = right - left
        window_height = bottom - top
        
        # 移动鼠标到窗口中心
        pyautogui.moveTo(left + window_width // 2, top + window_height // 2)
        
        # 初始化截图列表
        screenshots = []
        
        # 截取初始位置
        initial_screenshot = self.get_window_content()
        if initial_screenshot:
            screenshots.append(initial_screenshot)
        
        # 模拟滚动并截图
        for i in range(max_scrolls):
            # 模拟向下滚动
            pyautogui.scroll(-100)  # 负值表示向下滚动
            time.sleep(scroll_pause)
            
            # 截取当前内容
            current_screenshot = self.get_window_content()
            if current_screenshot:
                screenshots.append(current_screenshot)
            
            # 检查是否已经滚动到底部
            if len(screenshots) > 1:
                last_screenshot = screenshots[-2]
                current_screenshot = screenshots[-1]
                if self._images_are_similar(last_screenshot, current_screenshot):
                    print("已滚动到底部")
                    break
        
        # 拼接截图
        if screenshots:
            return self._stitch_images(screenshots)
        else:
            return None
    
    def _images_are_similar(self, img1, img2, threshold=95):
        """
        比较两个图像是否相似
        :param img1: 第一个图像
        :param img2: 第二个图像
        :param threshold: 相似度阈值（0-100）
        :return: 是否相似
        """
        # 调整图像大小以加快比较速度
        img1 = img1.resize((100, 100))
        img2 = img2.resize((100, 100))
        
        # 转换为灰度图像
        img1_gray = img1.convert('L')
        img2_gray = img2.convert('L')
        
        # 计算像素差异
        diff = 0
        for x in range(100):
            for y in range(100):
                diff += abs(img1_gray.getpixel((x, y)) - img2_gray.getpixel((x, y)))
        
        # 计算相似度
        max_diff = 100 * 100 * 255
        similarity = 100 - (diff / max_diff) * 100
        
        return similarity > threshold
    
    def _stitch_images(self, images):
        """
        拼接图像
        :param images: 图像列表
        :return: 拼接后的图像
        """
        if not images:
            return None
        
        # 计算总高度
        total_height = sum(img.height for img in images)
        max_width = max(img.width for img in images)
        
        # 创建新图像
        result = Image.new('RGB', (max_width, total_height))
        
        # 拼接图像
        y_offset = 0
        for img in images:
            result.paste(img, (0, y_offset))
            y_offset += img.height
        
        return result
    
    def get_current_time_filename(self, prefix="screenshot", extension="png"):
        """
        获取当前时间作为文件名
        :param prefix: 文件名前缀
        :param extension: 文件扩展名
        :return: 格式化的文件名
        """
        current_time = datetime.now()
        return f"{prefix}_{current_time.strftime('%Y%m%d_%H%M%S')}.{extension}"
    
    def delete_old_screenshots(self, directory, days=1):
        """
        删除指定目录中指定天数前的截图
        :param directory: 目录路径
        :param days: 天数
        """
        if not os.path.exists(directory):
            return
        
        cutoff_date = datetime.now() - timedelta(days=days)
        print(f"删除 {days} 天前的截图...")
        
        for filename in os.listdir(directory):
            if filename.endswith(('.png', '.jpg', '.jpeg')):
                file_path = os.path.join(directory, filename)
                try:
                    # 尝试从文件名中提取日期
                    # 假设文件名格式为 prefix_YYYYMMDD_HHMMSS.png
                    date_str = filename.split('_')[1]
                    file_date = datetime.strptime(date_str, '%Y%m%d')
                    
                    if file_date < cutoff_date:
                        os.remove(file_path)
                        print(f"已删除旧截图: {filename}")
                except Exception as e:
                    # 如果文件名格式不符合预期，跳过
                    pass
    
    def save_content(self, content, directory=".", prefix="screenshot"):
        """
        保存内容到文件
        :param content: 要保存的内容（可以是图像或文本）
        :param directory: 保存目录
        :param prefix: 文件名前缀
        :return: 保存的文件路径
        """
        # 创建保存目录
        if not os.path.exists(directory):
            os.makedirs(directory)
        
        # 生成带时间戳的文件名
        filename = self.get_current_time_filename(prefix=prefix)
        file_path = os.path.join(directory, filename)
        
        if isinstance(content, Image.Image):
            content.save(file_path)
            print(f"图像已保存到: {file_path}")
        else:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(str(content))
            print(f"内容已保存到: {file_path}")
        
        return file_path
    
    def start_monitoring(self, interval=1, duration=None, output_dir="."):
        """
        开始实时监控窗口内容
        :param interval: 监控间隔（秒）
        :param duration: 监控持续时间（秒），如果为None则无限期监控
        :param output_dir: 输出目录
        """
        if not self.window_rect:
            print("窗口未初始化")
            return
        
        # 创建输出目录
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 删除旧截图
        self.delete_old_screenshots(output_dir)
        
        print(f"开始监控窗口，间隔: {interval}秒")
        start_time = time.time()
        last_content = None
        frame_count = 0
        
        try:
            while True:
                # 检查是否达到持续时间
                if duration and time.time() - start_time > duration:
                    print("监控时间已到，停止监控")
                    break
                
                # 获取当前窗口内容
                current_content = self.get_window_content()
                if current_content:
                    # 检查内容是否变化
                    if last_content is None or not self._images_are_similar(current_content, last_content):
                        print(f"检测到内容变化，保存第{frame_count}帧")
                        # 保存当前内容，使用时间戳作为文件名
                        self.save_content(current_content, output_dir, f"frame_{frame_count}")
                        last_content = current_content
                        frame_count += 1
                
                # 等待指定的间隔时间
                time.sleep(interval)
        except KeyboardInterrupt:
            print("用户中断，停止监控")
        except Exception as e:
            print(f"监控过程中发生错误: {e}")
        finally:
            print(f"监控结束，共保存{frame_count}帧")

def send_to_wechat(file_path, friend_name="文件传输助手"):
    """
    简化版微信发送功能
    :param file_path: 文件路径
    :param friend_name: 好友名称
    """
    try:
        print("开始发送文件到微信...")
        
        # 打开微信
        print("正在打开微信...")
        subprocess.Popen('start wechat:', shell=True)
        time.sleep(5)  # 增加等待时间，确保微信完全启动
        
        # 按Ctrl+Alt+W打开微信主窗口
        print("正在打开微信主窗口...")
        pyautogui.hotkey('ctrl', 'alt', 'w')
        time.sleep(3)
        
        # 按F3打开搜索框
        print("正在打开搜索框...")
        pyautogui.press('f3')
        time.sleep(2)
        
        # 输入好友名称
        print(f"正在搜索好友: {friend_name}...")
        pyautogui.typewrite(friend_name)
        time.sleep(2)
        
        # 按Enter键选择好友
        print("正在选择好友...")
        pyautogui.press('enter')
        time.sleep(3)
        
        # 按Ctrl+O打开文件发送对话框
        print("正在打开文件发送对话框...")
        pyautogui.hotkey('ctrl', 'o')
        time.sleep(3)
        
        # 输入文件路径
        print(f"正在选择文件: {file_path}...")
        pyautogui.typewrite(file_path)
        time.sleep(2)
        
        # 按Enter键选择文件
        print("正在确认文件...")
        pyautogui.press('enter')
        time.sleep(3)
        
        # 按Enter键发送文件
        print("正在发送文件...")
        pyautogui.press('enter')
        time.sleep(5)
        
        print(f"文件 {file_path} 已成功发送给微信好友 {friend_name}")
    except Exception as e:
        print(f"发送微信消息时发生错误: {e}")

if __name__ == "__main__":
    # 示例用法
    # 通过窗口标题捕获
    # capture = WindowCapture(window_title="记事本")
    
    # 通过窗口位置捕获（示例位置，需要根据实际情况调整）
    capture = WindowCapture(window_position=(100, 100, 800, 600))
    
    # 删除旧截图
    capture.delete_old_screenshots(".")
    
    # 获取当前窗口内容
    current_content = capture.get_window_content()
    if current_content:
        current_file = capture.save_content(current_content, ".", "current_window")
    
    # 捕获滚动内容
    scrolling_content = capture.capture_scrolling_content()
    if scrolling_content:
        scrolling_file = capture.save_content(scrolling_content, ".", "scrolling_window")
    
    # 开始实时监控（示例：监控10秒，间隔0.5秒）
    print("\n开始实时监控...")
    capture.start_monitoring(interval=0.5, duration=10, output_dir="monitor_frames")
    
    # 直接发送截图给微信好友
    print("\n发送截图给微信好友...")
    if 'scrolling_file' in locals():
        send_to_wechat(scrolling_file)
    else:
        print("没有可发送的滚动截图")
    
    print("\n程序执行完成")