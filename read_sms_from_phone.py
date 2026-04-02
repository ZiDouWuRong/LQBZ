"""
从手机读取短信
功能：通过ADB读取手机中的短信，特别是来自山东电力和青岛供电公司的短信
"""

import os
import subprocess
import time
import re
from datetime import datetime

# 配置
CONFIG = {
    # 监控的短信发送者号码
    "MONITOR_SENDERS": ["106388895598", "1068191405349112605"],
    # 短信内容关键词
    "KEYWORD": "用户",
}

def check_adb_connection():
    """检查ADB连接状态"""
    try:
        result = subprocess.run(["adb", "devices"], capture_output=True, text=True, check=True)
        devices = result.stdout.strip().split('\n')[1:]
        connected_devices = [device.split('\t')[0] for device in devices if 'device' in device]
        return len(connected_devices) > 0
    except Exception as e:
        print(f"ADB连接检查失败: {e}")
        return False

def read_sms_from_phone():
    """从手机读取短信"""
    try:
        # 执行ADB命令读取短信
        result = subprocess.run(["adb", "shell", "content", "query", "--uri", "content://sms/inbox"], 
                               capture_output=True, text=True, check=True)
        
        # 解析短信数据
        sms_list = []
        lines = result.stdout.strip().split('\n')
        
        for line in lines:
            if line.strip():
                # 提取短信信息
                sms_data = parse_sms_line(line)
                if sms_data:
                    sms_list.append(sms_data)
        
        return sms_list
        
    except Exception as e:
        print(f"读取短信失败: {e}")
        return []

def parse_sms_line(line):
    """解析短信行数据"""
    try:
        # 提取发送者、内容和时间
        # 示例行格式: _id=123 thread_id=456 address=106388895598 person=null date=1620000000000 protocol=0 read=1 status=-1 type=1 reply_path_present=0 subject=null body=用户您好，因线路检修，您所在区域将于今天停电 service_center=null
        parts = line.split(' ')
        sms_data = {}
        
        for part in parts:
            if '=' in part:
                key, value = part.split('=', 1)
                if key == 'address':
                    sms_data['sender'] = value
                elif key == 'body':
                    sms_data['content'] = value
                elif key == 'date':
                    # 转换时间戳为可读格式
                    try:
                        timestamp = int(value)
                        # 转换为本地时间
                        sms_data['date'] = datetime.fromtimestamp(timestamp / 1000).strftime('%Y-%m-%d %H:%M:%S')
                    except Exception:
                        sms_data['date'] = ''
        
        # 验证数据完整性
        if 'sender' in sms_data and 'content' in sms_data and 'date' in sms_data:
            return sms_data
        return None
        
    except Exception as e:
        print(f"解析短信行失败: {e}")
        return None

def filter_relevant_sms(sms_list):
    """过滤相关的短信"""
    relevant_sms = []
    
    for sms in sms_list:
        # 检查是否是监控的发送者
        if sms.get('sender') in CONFIG["MONITOR_SENDERS"]:
            # 检查是否包含关键词
            if CONFIG["KEYWORD"] in sms.get('content', ''):
                relevant_sms.append(sms)
    
    return relevant_sms

def add_sms_to_system(sms_list):
    """将短信添加到系统中"""
    try:
        # 导入SMSData类
        from sms_server import SMSData
        sms_data = SMSData()
        
        added_count = 0
        for sms in sms_list:
            if sms_data.add_sms(sms):
                added_count += 1
                print(f"添加短信成功: 发送者={sms['sender']}, 内容={sms['content'][:50]}...")
        
        return added_count
        
    except Exception as e:
        print(f"添加短信到系统失败: {e}")
        return 0

def main():
    """主函数"""
    print("=" * 60)
    print("从手机读取短信")
    print("=" * 60)
    
    # 检查ADB连接
    if not check_adb_connection():
        print("未检测到连接的设备，请确保手机已连接并开启USB调试模式")
        return
    
    print("检测到设备，开始读取短信...")
    
    # 读取短信
    sms_list = read_sms_from_phone()
    print(f"共读取到 {len(sms_list)} 条短信")
    
    # 过滤相关短信
    relevant_sms = filter_relevant_sms(sms_list)
    print(f"过滤后相关短信数量: {len(relevant_sms)}")
    
    # 添加到系统
    if relevant_sms:
        added_count = add_sms_to_system(relevant_sms)
        print(f"成功添加 {added_count} 条短信到系统")
        
        # 检查是否需要发送通知
        from sms_server import SMSData
        sms_data = SMSData()
        count = sms_data.count_power_cuts()
        print(f"昨天包含'用户'的停电短信数量: {count}")
        
        if count >= 5 and not sms_data.has_notified_today():
            print("达到停电阈值，准备发送通知...")
            # 构建通知消息
            message = f"【停电提醒】\n昨天共收到 {count} 条停电通知短信\n涉及用户停电情况，请关注！"
            
            # 发送微信通知
            from send_wechat_to_user import send_message_to_user
            success = send_message_to_user("自己，移动", message)
            if success:
                print("微信通知发送成功")
                sms_data.mark_notified_today(count)
            else:
                print("微信通知发送失败")
    else:
        print("没有找到相关的短信")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
