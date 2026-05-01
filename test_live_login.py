#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys
import urllib.request
import urllib.error
import json

print("=" * 60)
print("测试登录功能")
print("=" * 60)

base_url = "http://localhost:5000"

print()
print("测试账号:")
print("  管理员: admin / admin123")
print("  读者: reader1 / reader123")
print("  读者: reader2 / reader123")
print("  读者: reader3 / reader123")
print()

test_cases = [
    ('admin', 'admin123', True),
    ('reader1', 'reader123', True),
    ('admin', 'wrong', False),
]

for username, password, should_succeed in test_cases:
    print(f"\n测试: 用户名='{username}', 密码='{password}'")
    
    try:
        req_data = json.dumps({'username': username, 'password': password}).encode('utf-8')
        req = urllib.request.Request(
            f"{base_url}/v1/user/login",
            data=req_data,
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            if result.get('status'):
                print(f"  [OK] 登录成功!")
                print(f"       user_id: {result['data']['user_id']}")
                print(f"       role: {result['data']['role']}")
                
                if not should_succeed:
                    print(f"  [WARNING] 期望失败但实际成功了!")
            else:
                print(f"  [FAIL] 登录失败: {result.get('errMsg', '未知错误')}")
                
                if should_succeed:
                    print(f"  [WARNING] 期望成功但实际失败了!")
                    
    except urllib.error.URLError as e:
        print(f"  [ERROR] 连接失败: {e}")
    except Exception as e:
        print(f"  [ERROR] 错误: {e}")
        import traceback
        traceback.print_exc()

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
print()
print("请在浏览器中访问 http://localhost:5000 进行测试")
print("点击右上角的'登录'按钮，输入测试账号进行登录")
