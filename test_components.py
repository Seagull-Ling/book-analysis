#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("测试登录 API 的各个组件")
print("=" * 60)

print()
print("1. 测试 User 模型:")
from BookAnalysis.models.user import User

user_model = User()

print(f"   数据文件: {user_model._data_file}")
print(f"   文件存在: {os.path.exists(user_model._data_file)}")

print()
print("2. 测试 get_by_username:")
user = user_model.get_by_username('admin')
print(f"   admin 用户: {user}")
print(f"   user_id 类型: {type(user['user_id'])}")

print()
print("3. 测试 authenticate:")
user = user_model.authenticate('admin', 'admin123')
print(f"   认证结果: {user}")
if user:
    print(f"   user_id 类型: {type(user['user_id'])}")
    print(f"   user_id 值: {user['user_id']}")

print()
print("4. 测试 update_last_login:")
try:
    result = user_model.update_last_login(1)
    print(f"   update_last_login 结果: {result}")
except Exception as e:
    print(f"   update_last_login 错误: {e}")
    import traceback
    traceback.print_exc()

print()
print("5. 测试 session 存储:")
from flask import Flask, session

test_app = Flask(__name__)
test_app.secret_key = 'test_secret_key'

with test_app.test_request_context():
    session['user_id'] = user['user_id']
    session['username'] = user['username']
    session['role'] = user['role']
    
    print(f"   session 中的 user_id: {session['user_id']}")
    print(f"   session 中的 user_id 类型: {type(session['user_id'])}")

print()
print("6. 测试 jsonify:")
from flask import jsonify
import json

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

print(f"   test_data: {test_data}")
print(f"   user_id 类型: {type(test_data['data']['user_id'])}")

try:
    json_str = json.dumps(test_data)
    print(f"   json.dumps 成功: {json_str}")
except Exception as e:
    print(f"   json.dumps 错误: {e}")

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
