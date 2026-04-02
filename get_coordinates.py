import pyautogui
import time

print("5秒后将获取鼠标当前位置的坐标...")
print("请将鼠标移动到需要获取坐标的位置（如微信搜索框、文件发送按钮等）")
time.sleep(5)
x, y = pyautogui.position()
print(f"当前鼠标位置坐标: X={x}, Y={y}")
