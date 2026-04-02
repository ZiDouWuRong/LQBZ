"""
测试新的判断条件
功能：直接测试修改后的短信判断条件和通知功能
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sms_server import SMSData
from send_wechat_to_user import send_message_to_user

def test_new_conditions():
    """测试新的判断条件"""
    print("=" * 60)
    print("测试新的短信判断条件")
    print("=" * 60)
    
    # 加载数据
    sms_data = SMSData()
    print(f"已加载 {len(sms_data.sms_data.get('sms_list', []))} 条短信")
    
    # 统计今天的停电短信数量（按类别分类）
    stats = sms_data.count_power_cuts()
    print(f"\n今天停电短信统计:")
    print(f"  - 包含用户的平度地区: {stats['pingdu_user']} 条")
    print(f"  - 包含用户的其他地区: {stats['other_user']} 条")
    print(f"  - 不包含用户且不包含支线: {stats['non_user']} 条")
    
    # 检查是否需要发送通知
    from sms_server import CONFIG
    should_notify = False
    trigger_condition = ""
    
    # 判断各种条件
    if stats['pingdu_user'] >= CONFIG["PINGDU_USER_THRESHOLD"]:
        should_notify = True
        trigger_condition = f"包含用户的平度地区达到 {stats['pingdu_user']} 次（阈值: {CONFIG['PINGDU_USER_THRESHOLD']}）"
    elif stats['other_user'] >= CONFIG["OTHER_USER_THRESHOLD"]:
        should_notify = True
        trigger_condition = f"包含用户的其他地区达到 {stats['other_user']} 次（阈值: {CONFIG['OTHER_USER_THRESHOLD']}）"
    elif stats['non_user'] >= CONFIG["NON_USER_THRESHOLD"]:
        should_notify = True
        trigger_condition = f"不包含用户且不包含支线达到 {stats['non_user']} 次（阈值: {CONFIG['NON_USER_THRESHOLD']}）"
    
    print(f"\n是否需要发送通知: {should_notify}")
    if trigger_condition:
        print(f"触发条件: {trigger_condition}")
    
    # 检查是否已经发送过通知
    if not sms_data.has_notified_today():
        print("\n今天尚未发送通知")
        
        if should_notify:
            print("\n准备发送微信通知...")
            
            # 构建通知消息 - 显示每条短信的详细信息
            from datetime import datetime
            message = f"【停电提醒】\n"
            message += f"触发条件: {trigger_condition}\n"
            message += f"统计时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            message += f"━━━━━━━━━━━━━━━━━━━━\n"
            message += f"短信详情:\n"
            
            # 添加所有短信的详细信息
            for i, sms in enumerate(stats['monitor_sms'], 1):
                message += f"\n【短信 {i}】\n"
                message += f"发送者: {sms['sender']}\n"
                message += f"时间: {sms['date']}\n"
                message += f"内容: {sms['content']}\n"
                message += f"━━━━━━━━━━━━━━━━━━━━"
            
            message += f"\n\n总计: {len(stats['monitor_sms'])} 条停电通知短信"
            
            print(f"\n通知消息:")
            print(message)
            print("\n发送微信通知...")
            
            # 发送微信通知
            success = send_message_to_user("自己，移动", message)
            if success:
                print("\n✓ 微信通知发送成功")
                # 标记今天已通知
                total_count = stats['pingdu_user'] + stats['other_user'] + stats['non_user']
                sms_data.mark_notified_today(total_count)
            else:
                print("\n✗ 微信通知发送失败")
    else:
        print("\n今天已经发送过通知了")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_new_conditions()
