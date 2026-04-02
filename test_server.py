import requests
import json

# 测试服务器是否能正常接收请求
def test_server():
    url = "http://192.168.1.2:8088"
    
    # 测试GET请求
    print("测试GET请求...")
    try:
        response = requests.get(url, timeout=5)
        print(f"GET请求成功，状态码: {response.status_code}")
        print(f"响应内容: {response.text[:500]}...")
    except Exception as e:
        print(f"GET请求失败: {e}")
    
    # 测试POST请求
    print("\n测试POST请求...")
    test_data = {
        "sender": "106388895598",
        "content": "测试短信内容，包含用户",
        "date": "2026-04-01 12:00:00"
    }
    
    try:
        response = requests.post(url, json=test_data, headers={"Content-Type": "application/json"}, timeout=5)
        print(f"POST请求成功，状态码: {response.status_code}")
        print(f"响应内容: {response.json()}")
    except Exception as e:
        print(f"POST请求失败: {e}")

if __name__ == "__main__":
    test_server()
