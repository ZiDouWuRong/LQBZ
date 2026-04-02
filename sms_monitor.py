"""
短信监控和转发系统
功能：监控手机上的短信，当检测到符合条件的停电短信时，转发到微信
"""

import os
import time
import json
import re
from datetime import datetime, timedelta
from collections import defaultdict
import subprocess

# 配置
CONFIG = {
    # 监控的短信发送者号码
    "MONITOR_SENDERS": ["106388895598", "1068191405349112605"],
    # 微信接收者（微信号或昵称）
    "WECHAT_RECIPIENT": "zidou110",
    # 短信内容关键词
    "KEYWORD": "用户",
    # 停电次数阈值
    "POWER_CUT_THRESHOLD": 5,
    # 数据文件路径
    "DATA_FILE": "sms_data.json",
    # 检查间隔（秒）
    "CHECK_INTERVAL": 60,
}

class SMSMonitor:
    def __init__(self):
        self.data_file = CONFIG["DATA_FILE"]
        self.sms_data = self.load_data()
        
    def load_data(self):
        """加载已保存的短信数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载数据文件出错: {e}")
                return {"processed_sms": [], "daily_stats": {}}
        return {"processed_sms": [], "daily_stats": {}}
    
    def save_data(self):
        """保存短信数据到文件"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.sms_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据文件出错: {e}")
    
    def get_sms_from_phone(self):
        """
        从手机获取短信
        使用 ADB 命令读取手机短信数据库
        """
        sms_list = []
        
        try:
            # 获取短信数据库内容
            # 注意：需要手机已root或使用有权限的ADB
            cmd = [
                "./platform-tools/adb.exe", "shell", "content", "query", 
                "--uri", "content://sms/inbox",
                "--projection", "address,body,date"
            ]
            
            result = subprocess.run(cmd, capture_output=True, timeout=30)
            
            if result.returncode == 0:
                # 尝试多种编码解码
                try:
                    output = result.stdout.decode('utf-8')
                except UnicodeDecodeError:
                    try:
                        output = result.stdout.decode('gbk')
                    except UnicodeDecodeError:
                        output = result.stdout.decode('utf-8', errors='ignore')
                
                lines = output.strip().split('\n')
                for line in lines:
                    # 解析短信内容
                    # 格式通常是: Row: N address=xxx, body=xxx, date=xxx
                    if 'address=' in line and 'body=' in line:
                        try:
                            # 提取发送者号码
                            address_match = re.search(r'address=([^,]+)', line)
                            # 提取短信内容
                            body_match = re.search(r'body=([^,]+)', line)
                            # 提取日期
                            date_match = re.search(r'date=(\d+)', line)
                            
                            if address_match and body_match:
                                address = address_match.group(1).strip()
                                body = body_match.group(1).strip()
                                date_str = ""
                                if date_match:
                                    timestamp = int(date_match.group(1))
                                    date_str = datetime.fromtimestamp(timestamp/1000).strftime('%Y-%m-%d %H:%M:%S')
                                
                                sms_list.append({
                                    "sender": address,
                                    "content": body,
                                    "date": date_str,
                                    "timestamp": timestamp if date_match else 0
                                })
                        except Exception as e:
                            print(f"解析短信行出错: {e}")
                            continue
            else:
                print(f"ADB命令执行失败: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            print("ADB命令超时")
        except Exception as e:
            print(f"获取短信时出错: {e}")
            
        return sms_list
    
    def is_target_sms(self, sms):
        """检查是否是目标短信"""
        sender = sms.get("sender", "")
        content = sms.get("content", "")
        
        # 检查发送者
        is_target_sender = any(target in sender for target in CONFIG["MONITOR_SENDERS"])
        
        # 检查内容关键词
        has_keyword = CONFIG["KEYWORD"] in content
        
        return is_target_sender and has_keyword
    
    def is_yesterday_sms(self, sms):
        """检查是否是昨天的短信"""
        sms_date = sms.get("date", "")
        if not sms_date:
            return False
        
        try:
            # 解析短信日期
            sms_datetime = datetime.strptime(sms_date.split()[0], '%Y-%m-%d')
            yesterday = datetime.now() - timedelta(days=1)
            return sms_datetime.date() == yesterday.date()
        except:
            return False
    
    def count_power_cuts(self, sms_list):
        """统计停电次数"""
        yesterday_sms = [sms for sms in sms_list if self.is_yesterday_sms(sms)]
        return len(yesterday_sms)
    
    def is_sms_processed(self, sms):
        """检查短信是否已处理过"""
        sms_id = f"{sms.get('sender')}_{sms.get('date')}_{sms.get('content', '')[:50]}"
        return sms_id in self.sms_data.get("processed_sms", [])
    
    def mark_sms_processed(self, sms):
        """标记短信为已处理"""
        sms_id = f"{sms.get('sender')}_{sms.get('date')}_{sms.get('content', '')[:50]}"
        if "processed_sms" not in self.sms_data:
            self.sms_data["processed_sms"] = []
        self.sms_data["processed_sms"].append(sms_id)
        # 只保留最近1000条记录
        self.sms_data["processed_sms"] = self.sms_data["processed_sms"][-1000:]
    
    def send_wechat_notification(self, message):
        """发送微信通知"""
        try:
            # 导入发送微信消息的模块
            from send_wechat_to_user import send_message_to_user
            
            success = send_message_to_user(CONFIG["WECHAT_RECIPIENT"], message)
            if success:
                print(f"✓ 微信通知发送成功: {message[:50]}...")
            else:
                print(f"✗ 微信通知发送失败")
            return success
            
        except Exception as e:
            print(f"发送微信通知时出错: {e}")
            return False
    
    def check_and_notify(self):
        """检查短信并发送通知"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始检查短信...")
        
        # 获取所有短信
        all_sms = self.get_sms_from_phone()
        print(f"  获取到 {len(all_sms)} 条短信")
        
        # 筛选目标短信
        target_sms = [sms for sms in all_sms if self.is_target_sms(sms)]
        print(f"  其中目标短信 {len(target_sms)} 条")
        
        # 统计昨天包含"用户"的停电短信数量
        yesterday_count = self.count_power_cuts(target_sms)
        print(f"  昨天包含'用户'的停电短信数量: {yesterday_count}")
        
        # 检查是否需要发送通知
        if yesterday_count >= CONFIG["POWER_CUT_THRESHOLD"]:
            # 检查今天是否已经发送过通知
            today_str = datetime.now().strftime('%Y-%m-%d')
            if self.sms_data.get("daily_stats", {}).get(today_str, {}).get("notified"):
                print(f"  今天已经发送过通知，跳过")
                return
            
            # 构建通知消息
            message = f"【停电提醒】\n昨天共收到 {yesterday_count} 条停电通知短信\n涉及用户停电情况，请关注！"
            
            # 添加短信详情
            yesterday_sms = [sms for sms in target_sms if self.is_yesterday_sms(sms)]
            for i, sms in enumerate(yesterday_sms[:5], 1):
                message += f"\n\n{i}. 发送者: {sms['sender']}\n   内容: {sms['content'][:100]}"
            
            if len(yesterday_sms) > 5:
                message += f"\n\n... 还有 {len(yesterday_sms) - 5} 条短信"
            
            # 发送通知
            if self.send_wechat_notification(message):
                # 标记今天已通知
                if "daily_stats" not in self.sms_data:
                    self.sms_data["daily_stats"] = {}
                self.sms_data["daily_stats"][today_str] = {"notified": True, "count": yesterday_count}
                self.save_data()
        else:
            print(f"  停电次数未达到阈值 ({CONFIG['POWER_CUT_THRESHOLD']}次)，不发送通知")
        
        # 标记所有目标短信为已处理
        for sms in target_sms:
            if not self.is_sms_processed(sms):
                self.mark_sms_processed(sms)
        
        self.save_data()
    
    def run(self):
        """运行监控循环"""
        print("=" * 60)
        print("短信监控和转发系统已启动")
        print("=" * 60)
        print(f"监控发送者: {CONFIG['MONITOR_SENDERS']}")
        print(f"微信接收者: {CONFIG['WECHAT_RECIPIENT']}")
        print(f"关键词: {CONFIG['KEYWORD']}")
        print(f"停电阈值: {CONFIG['POWER_CUT_THRESHOLD']}次")
        print(f"检查间隔: {CONFIG['CHECK_INTERVAL']}秒")
        print("=" * 60)
        
        while True:
            try:
                self.check_and_notify()
            except Exception as e:
                print(f"检查过程中出错: {e}")
            
            print(f"\n等待 {CONFIG['CHECK_INTERVAL']} 秒后再次检查...")
            time.sleep(CONFIG['CHECK_INTERVAL'])


def test_adb_connection():
    """测试ADB连接"""
    try:
        result = subprocess.run(["./platform-tools/adb.exe", "devices"], capture_output=True, text=True, timeout=10)
        print("ADB设备列表:")
        print(result.stdout)
        return "device" in result.stdout
    except Exception as e:
        print(f"ADB测试失败: {e}")
        return False


if __name__ == "__main__":
    # 测试ADB连接
    print("测试ADB连接...")
    if test_adb_connection():
        print("✓ ADB连接正常")
    else:
        print("✗ ADB连接失败，请检查：")
        print("  1. 手机是否已连接电脑")
        print("  2. 是否已开启USB调试")
        print("  3. ADB驱动是否安装正确")
        print("\n程序将在5秒后继续运行...")
        time.sleep(5)
    
    # 启动监控
    monitor = SMSMonitor()
    monitor.run()
