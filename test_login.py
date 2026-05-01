#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from BookAnalysis.models.user import User

print("=" * 60)
print("测试用户登录功能")
print("=" * 60)

user_model = User()

print("\n1. 检查数据文件路径:")
print(f"   数据文件: {user_model._data_file}")
print(f"   文件存在: {os.path.exists(user_model._data_file)}")

print("\n2. 读取所有用户:")
users = user_model.get_all()
print(f"   用户数量: {len(users)}")
for u in users:
    print(f"   - user_id: {u['user_id']}, username: {u['username']}, password: {u['password']}, role: {u['role']}")

print("\n3. 测试 get_by_username:")
test_usernames = ['admin', 'reader1', 'not_exist']
for username in test_usernames:
    user = user_model.get_by_username(username)
    if user:
        print(f"   找到用户 '{username}': {user}")
    else:
        print(f"   未找到用户 '{username}'")

print("\n4. 测试 authenticate:")
test_cases = [
    ('admin', 'admin123'),
    ('admin', 'wrong_password'),
    ('reader1', 'reader123'),
    ('not_exist', '123'),
]

for username, password in test_cases:
    user = user_model.authenticate(username, password)
    if user:
        print(f"   ✅ 登录成功: {username}/{password}")
    else:
        print(f"   ❌ 登录失败: {username}/{password}")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
