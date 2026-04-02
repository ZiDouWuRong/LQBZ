"""
测试短信接收功能
功能：模拟短信转发APP发送短信到服务器，测试完整的短信处理流程
"""

import requests
import json
from datetime import datetime, timedelta

# 服务器地址
SERVER_URL = "http://localhost:8088"

# 测试短信数据 - 模拟真实的山东电力和青岛供电公司短信
test_sms_list = [
    {
        "sender": "106388895598",  # 山东电力
        "content": "用户您好，因线路检修，您所在区域将于今天停电",
        "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d 10:00:00')
    },
    {
        "sender": "106388895598",  # 山东电力
        "content": "用户请注意，临时停电通知",
        "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d 11:00:00')
    },
    {
        "sender": "1068191405349112605",  # 青岛供电公司
        "content": "用户通知：计划停电",
        "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d 12:00:00')
    },
    {
        "sender": "106388895598",  # 山东电力
        "content": "用户提醒：停电信息",
        "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d 13:00:00')
    },
    {
        "sender": "1068191405349112605",  # 青岛供电公司
        "content": "用户公告：临时停电",
        "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d 14:00:00')
    },
    {
        "sender": "106388895598",  # 山东电力
        "content": "用户通知：线路检修",
        "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d 15:00:00')
    }
]

def send_test_sms(sms_data):
    """发送测试短信"""
    try:
        response = requests.post(
            SERVER_URL,
            json=sms_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"发送短信: 发送者={sms_data['sender']}")
        print(f"内容: {sms_data['content'][:50]}...")
        print(f"响应状态: {response.status_code}")
        print(f"响应内容: {response.text}")
        print("-" * 60)
        return response.status_code == 200
    except Exception as e:
        print(f"发送失败: {e}")
        print("-" * 60)
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("测试短信接收功能")
    print("=" * 60)
    print(f"服务器地址: {SERVER_URL}")
    print(f"测试短信数量: {len(test_sms_list)}")
    print("=" * 60)
    
    success_count = 0
    for i, sms in enumerate(test_sms_list, 1):
        print(f"发送第 {i} 条短信...")
        if send_test_sms(sms):
            success_count += 1
        # 间隔2秒发送，模拟真实情况
        import time
        time.sleep(2)
    
    print("=" * 60)
    print(f"测试完成: {success_count}/{len(test_sms_list)} 条短信发送成功")
    print("=" * 60)
    print("请查看服务器日志，确认：")
    print("1. 短信是否成功接收")
    print("2. 微信通知是否发送")
    print("3. 统计数量是否正确")
    print("4. 消息是否发送到'自己，移动'")


if __name__ == "__main__":
    main()
