"""
短信接收服务器
功能：接收来自短信转发APP的短信，当检测到符合条件的停电短信时，转发到微信
"""

import os
import time
import json
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

# 配置
CONFIG = {
    # 监控的短信发送者号码
    "MONITOR_SENDERS": ["106388895598", "1068191405349112605"],
    # 微信接收者（微信号或昵称）
    "WECHAT_RECIPIENT": "自己，移动",
    # 平度地区关键词
    "PINGDU_KEYWORD": "平度",
    # 支线关键词
    "BRANCH_LINE_KEYWORD": "(支线)",
    # 用户关键词
    "USER_KEYWORD": "用户",
    # 包含用户的平度地区：停电次数阈值
    "PINGDU_USER_THRESHOLD": 5,
    # 包含用户的其他地区：停电次数阈值
    "OTHER_USER_THRESHOLD": 4,
    # 不包含用户且不包含支线的：停电次数阈值
    "NON_USER_THRESHOLD": 2,
    # 数据文件路径
    "DATA_FILE": "sms_data.json",
    # 服务器端口
    "SERVER_PORT": 8088,
}

class SMSData:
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
                return {"sms_list": [], "processed_sms": [], "daily_stats": {}}
        return {"sms_list": [], "processed_sms": [], "daily_stats": {}}
    
    def save_data(self):
        """保存短信数据到文件"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.sms_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据文件出错: {e}")
    
    def add_sms(self, sms):
        """添加新短信"""
        if "sms_list" not in self.sms_data:
            self.sms_data["sms_list"] = []
        
        # 生成短信ID
        sms_id = f"{sms.get('sender')}_{sms.get('date')}_{sms.get('content', '')[:50]}"
        
        # 移除已存在的相同短信
        content = sms.get('content', '')
        date = sms.get('date', '')
        self.sms_data["sms_list"] = [
            existing_sms for existing_sms in self.sms_data.get("sms_list", [])
            if not (
                existing_sms.get('content', '') == content and
                existing_sms.get('date', '') == date
            )
        ]
        
        # 移除已存在的ID
        self.sms_data["processed_sms"] = [
            existing_id for existing_id in self.sms_data.get("processed_sms", [])
            if existing_id != sms_id
        ]
        
        # 添加新短信
        self.sms_data["sms_list"].append(sms)
        self.sms_data["processed_sms"].append(sms_id)
        
        # 只保留最近1000条记录
        self.sms_data["sms_list"] = self.sms_data["sms_list"][-1000:]
        self.sms_data["processed_sms"] = self.sms_data["processed_sms"][-1000:]
        
        self.save_data()
        return True
    
    def get_today_sms(self):
        """获取今天的短信"""
        today = datetime.now()
        today_date = today.strftime('%Y-%m-%d')
        
        return [
            sms for sms in self.sms_data.get("sms_list", [])
            if sms.get("date", "").startswith(today_date)
        ]
    
    def count_power_cuts(self):
        """统计今天的停电短信数量（按类别分类）"""
        today_sms = self.get_today_sms()
        monitor_sms = [
            sms for sms in today_sms
            if sms.get("sender") in CONFIG["MONITOR_SENDERS"]
        ]
        
        # 分类统计
        pingdu_user_count = 0  # 包含用户的平度地区
        other_user_count = 0    # 包含用户的其他地区
        non_user_count = 0      # 不包含用户且不包含支线的
        
        for sms in monitor_sms:
            content = sms.get("content", "")
            has_user = CONFIG["USER_KEYWORD"] in content
            has_pingdu = CONFIG["PINGDU_KEYWORD"] in content
            has_branch_line = CONFIG["BRANCH_LINE_KEYWORD"] in content
            
            if has_user:
                if has_pingdu:
                    pingdu_user_count += 1
                else:
                    other_user_count += 1
            else:
                if not has_branch_line:
                    non_user_count += 1
        
        return {
            "pingdu_user": pingdu_user_count,
            "other_user": other_user_count,
            "non_user": non_user_count,
            "monitor_sms": monitor_sms
        }
    
    def has_notified_today(self):
        """检查今天是否已经通知"""
        today_str = datetime.now().strftime('%Y-%m-%d')
        return self.sms_data.get("daily_stats", {}).get(today_str, {}).get("notified", False)
    
    def mark_notified_today(self, count):
        """标记今天已通知"""
        today_str = datetime.now().strftime('%Y-%m-%d')
        if "daily_stats" not in self.sms_data:
            self.sms_data["daily_stats"] = {}
        self.sms_data["daily_stats"][today_str] = {"notified": True, "count": count}
        self.save_data()

# 移除未使用的SMSHandler类和check_outage_threshold函数

def start_server():
    """启动HTTP服务器"""
    server_address = ('', CONFIG['SERVER_PORT'])
    httpd = HTTPServer(server_address, SMSRequestHandler)
    print("=" * 60)
    print(f"服务器启动成功！")
    print(f"服务器地址: http://localhost:{CONFIG['SERVER_PORT']}")
    print(f"监控发送者: {CONFIG['MONITOR_SENDERS']}")
    print(f"微信接收者: {CONFIG['WECHAT_RECIPIENT']}")
    print(f"通知阈值:")
    print(f"  - 包含用户的平度地区: {CONFIG['PINGDU_USER_THRESHOLD']} 次")
    print(f"  - 包含用户的其他地区: {CONFIG['OTHER_USER_THRESHOLD']} 次")
    print(f"  - 不包含用户且不包含支线: {CONFIG['NON_USER_THRESHOLD']} 次")
    print("=" * 60)
    print("请在短信转发APP中配置以下信息:")
    print(f"- 转发URL: http://{get_local_ip()}:{CONFIG['SERVER_PORT']}")
    print("- 请求方式: POST")
    print("- 数据格式: JSON")
    print("- 数据字段: {\"sender\": \"发送者号码\", \"content\": \"短信内容\", \"date\": \"发送时间\"}")
    print("=" * 60)
    httpd.serve_forever()

class SMSRequestHandler(BaseHTTPRequestHandler):
    """处理HTTP请求"""
    
    def do_GET(self):
        """处理GET请求"""
        self.send_response(200)
        self.send_header('Content-type', 'text/plain; charset=utf-8')
        self.end_headers()
        
        # 构建简单的响应内容
        response = f"短信转发服务器\n"
        response += f"===================================\n"
        response += f"服务器状态: 运行正常\n"
        response += f"监听端口: {CONFIG['SERVER_PORT']}\n"
        response += f"本地地址: http://{get_local_ip()}:{CONFIG['SERVER_PORT']}\n"
        response += f"===================================\n"
        response += f"监控发送者: {CONFIG['MONITOR_SENDERS']}\n"
        response += f"微信接收者: {CONFIG['WECHAT_RECIPIENT']}\n"
        response += f"===================================\n"
        response += f"通知阈值:\n"
        response += f"  - 包含用户的平度地区: {CONFIG['PINGDU_USER_THRESHOLD']} 次\n"
        response += f"  - 包含用户的其他地区: {CONFIG['OTHER_USER_THRESHOLD']} 次\n"
        response += f"  - 不包含用户且不包含支线: {CONFIG['NON_USER_THRESHOLD']} 次\n"
        response += f"===================================\n"
        response += f"短信转发APP配置:\n"
        response += f"- 转发URL: http://{get_local_ip()}:{CONFIG['SERVER_PORT']}\n"
        response += f"- 请求方式: POST\n"
        response += f"- Content-Type: application/json\n"
        response += f"- 请求体: {{\"sender\": \"{{sender}}\", \"content\": \"{{content}}\", \"date\": \"{{date}}\"}}\n"
        response += f"===================================\n"
        response += f"今天: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        
        self.wfile.write(response.encode('utf-8'))
    
    def do_POST(self):
        """处理POST请求（接收短信）"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            print(f"收到POST请求，长度: {content_length}")
            
            if content_length > 0:
                post_data = self.rfile.read(content_length)
                print(f"请求数据: {post_data}")
                
                # 尝试不同的编码解析
                try:
                    decoded_data = post_data.decode('utf-8')
                    print(f"UTF-8解码后: {decoded_data}")
                except UnicodeDecodeError:
                    try:
                        decoded_data = post_data.decode('gbk')
                        print(f"GBK解码后: {decoded_data}")
                    except UnicodeDecodeError:
                        decoded_data = post_data.decode('latin-1')
                        print(f"Latin-1解码后: {decoded_data}")
                
                # 解析JSON数据
                try:
                    data = json.loads(decoded_data)
                    print(f"解析后的数据: {data}")
                    
                    # 处理短信（不验证字段，直接存储）
                    # 检查sender字段是否正确，如果不正确，尝试从content中提取
                    sender = data.get('sender', '未知')
                    content = data.get('content', '无')
                    
                    # 强制从content中提取发送者号码，因为sender字段是模板变量
                    if content:
                        # 提取content中的发送者号码（11-14位数字）
                        import re
                        # 尝试匹配任何位置的数字
                        sender_match = re.search(r'(\d{11,14})', content)
                        if sender_match:
                            sender = sender_match.group(1)
                            # 从content中移除发送者号码
                            content = content.replace(sender, '').strip()
                            print(f"从内容中提取发送者: {sender}")
                            print(f"提取后的内容: {content}")
                    
                    # 构建正确的短信数据
                    # 如果date是模板变量，使用当前时间
                    date = data.get('date', '')
                    if date in ['[date]', '{{date}}']:
                        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    
                    sms_data_dict = {
                        'sender': sender,
                        'content': content,
                        'date': date
                    }
                    
                    sms_data = SMSData()
                    if sms_data.add_sms(sms_data_dict):
                        print(f"收到短信: 发送者={sender}, 内容={content[:50]}...")
                        
                        # 检查是否需要发送通知
                        try:
                            # 解析当前短信中的停电次数
                            import re
                            outage_count_match = re.search(r'最少已发生(\d+)次停电', content)
                            outage_count = int(outage_count_match.group(1)) if outage_count_match else 0
                            
                            # 判断短信类型
                            has_user = CONFIG["USER_KEYWORD"] in content
                            has_pingdu = CONFIG["PINGDU_KEYWORD"] in content
                            has_branch_line = CONFIG["BRANCH_LINE_KEYWORD"] in content
                            
                            # 检查是否需要发送通知
                            should_notify = False
                            trigger_condition = ""
                            
                            # 判断各种条件
                            if has_user:
                                if has_pingdu:
                                    if outage_count >= CONFIG["PINGDU_USER_THRESHOLD"]:
                                        should_notify = True
                                        trigger_condition = f"包含用户的平度地区，停电次数达到 {outage_count} 次（阈值: {CONFIG['PINGDU_USER_THRESHOLD']}）"
                                else:
                                    if outage_count >= CONFIG["OTHER_USER_THRESHOLD"]:
                                        should_notify = True
                                        trigger_condition = f"包含用户的其他地区，停电次数达到 {outage_count} 次（阈值: {CONFIG['OTHER_USER_THRESHOLD']}）"
                            else:
                                if not has_branch_line:
                                    if outage_count >= CONFIG["NON_USER_THRESHOLD"]:
                                        should_notify = True
                                        trigger_condition = f"不包含用户且不包含支线，停电次数达到 {outage_count} 次（阈值: {CONFIG['NON_USER_THRESHOLD']}）"
                            
                            # 如果需要通知，则发送通知
                            if should_notify:
                                # 构建通知消息 - 只显示短信的核心内容
                                # 移除额外信息（SIM卡信息、时间戳、设备信息等）
                                core_content = content.split('\n')[0]  # 只保留第一行核心内容
                                message = core_content
                                
                                # 发送微信通知
                                from send_wechat_to_user import send_message_to_user
                                if send_message_to_user(CONFIG['WECHAT_RECIPIENT'], message):
                                    print("微信通知发送成功")
                                else:
                                    print("微信通知发送失败")
                            else:
                                print(f"未达到通知阈值，不发送通知（停电次数: {outage_count}）")
                        except Exception as e:
                            print(f"处理通知时出错: {e}")
                            # 打印详细的错误信息，包括堆栈跟踪
                            import traceback
                            traceback.print_exc()
                        
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json; charset=utf-8')
                        self.end_headers()
                        self.wfile.write(json.dumps({"status": "success", "message": "短信已处理"}).encode('utf-8'))
                    else:
                        print(f"短信已存在: 发送者={sender}, 内容={content[:50]}...")
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json; charset=utf-8')
                        self.end_headers()
                        self.wfile.write(json.dumps({"status": "success", "message": "短信已存在"}).encode('utf-8'))
                except json.JSONDecodeError as e:
                    print(f"JSON解析错误: {str(e)}")
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json; charset=utf-8')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "无效的JSON格式"}).encode('utf-8'))
            else:
                print("没有请求数据")
                self.send_response(400)
                self.send_header('Content-type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "没有请求数据"}).encode('utf-8'))
                
        except Exception as e:
            print(f"处理短信时出错: {str(e)}")
            self.send_response(500)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({"error": f"服务器错误: {str(e)}"}).encode('utf-8'))

def get_local_ip():
    """获取本地IP地址"""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


def test_server():
    """测试服务器"""
    print("测试服务器功能...")
    
    # 测试数据加载
    sms_data = SMSData()
    print(f"已加载 {len(sms_data.sms_data.get('sms_list', []))} 条短信")
    
    # 测试添加短信
    test_sms = {
        "sender": "106388895598",
        "content": "用户您好，因线路检修，您所在区域将于今天停电",
        "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
    }
    
    if sms_data.add_sms(test_sms):
        print("测试短信添加成功")
    else:
        print("测试短信已存在")
    
    # 测试统计
    stats = sms_data.count_power_cuts()
    print(f"今天停电短信统计:")
    print(f"  - 包含用户的平度地区: {stats['pingdu_user']} 条")
    print(f"  - 包含用户的其他地区: {stats['other_user']} 条")
    print(f"  - 不包含用户且不包含支线: {stats['non_user']} 条")


if __name__ == "__main__":
    # 测试服务器功能
    test_server()
    
    # 启动服务器
    start_server()
