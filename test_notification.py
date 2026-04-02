"""
测试微信通知功能
功能：手动触发微信通知，测试完整的通知流程
"""

import json
import os
from datetime import datetime, timedelta

# 导入必要的模块
from sms_server import SMSData, CONFIG
from send_wechat_to_user import send_message_to_user

def test_notification():
    """测试微信通知"""
    print("=" * 60)
    print("测试微信通知功能")
    print("=" * 60)
    
    # 加载短信数据
    sms_data = SMSData()
    
    # 统计昨天的停电短信数量
    count = sms_data.count_power_cuts()
    print(f"昨天停电短信数量: {count}")
    
    # 检查是否达到阈值
    if count >= CONFIG["POWER_CUT_THRESHOLD"]:
        # 构建通知消息
        message = f"【停电提醒】\n昨天共收到 {count} 条停电通知短信\n涉及用户停电情况，请关注！"
        
        # 添加短信详情
        yesterday_sms = sms_data.get_yesterday_sms()
        target_sms = [
            sms for sms in yesterday_sms
            if sms.get("sender") in CONFIG["MONITOR_SENDERS"] and CONFIG["KEYWORD"] in sms.get("content", "")
        ]
        
        for i, sms in enumerate(target_sms[:5], 1):
            message += f"\n\n{i}. 发送者: {sms['sender']}\n   内容: {sms['content'][:100]}"
        
        if len(target_sms) > 5:
            message += f"\n\n... 还有 {len(target_sms) - 5} 条短信"
        
        print(f"\n准备发送通知: {message[:100]}...")
        
        # 发送微信通知
        success = send_message_to_user(CONFIG["WECHAT_RECIPIENT"], message)
        
        if success:
            print("✓ 微信通知发送成功")
            # 标记今天已通知
            sms_data.mark_notified_today(count)
        else:
            print("✗ 微信通知发送失败")
    else:
        print(f"✗ 停电次数未达到阈值 ({CONFIG['POWER_CUT_THRESHOLD']}次)")
    
    print("=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_notification()
