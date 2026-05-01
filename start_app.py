#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import traceback

print("=" * 60)
print("测试 User 模型的 convert_numpy_types")
print("=" * 60)

from BookAnalysis.models.user import User

user_model = User()

print()
print("1. 测试 get_by_username:")
try:
    user = user_model.get_by_username('admin')
    print(f"   用户: {user}")
    print(f"   user_id 类型: {type(user['user_id'])}")
    print(f"   user_id 值: {user['user_id']}")
except Exception as e:
    print(f"   错误: {e}")
    traceback.print_exc()

print()
print("2. 测试 authenticate:")
try:
    user = user_model.authenticate('admin', 'admin123')
    print(f"   认证结果: {user}")
    if user:
        print(f"   user_id 类型: {type(user['user_id'])}")
        print(f"   user_id 值: {user['user_id']}")
except Exception as e:
    print(f"   错误: {e}")
    traceback.print_exc()

print()
print("3. 测试 update_last_login:")
try:
    result = user_model.update_last_login(1)
    print(f"   update_last_login 结果: {result}")
except Exception as e:
    print(f"   错误: {e}")
    traceback.print_exc()

print()
print("4. 测试 json.dumps:")
import json

try:
    test_data = {
        'errMsg': '',
        'status': True,
        'data': {
            'user_id': user['user_id'],
            'username': user['username'],
            'role': user['role'],
            'email': user.get('email', '')
        }
    }
    json_str = json.dumps(test_data)
    print(f"   json.dumps 成功: {json_str}")
except Exception as e:
    print(f"   json.dumps 错误: {e}")
    traceback.print_exc()

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
