#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify, request, session, Blueprint
import json

test_app = Flask(__name__)
test_app.secret_key = 'test_secret_key'

test_api = Blueprint('test_api', __name__)

from BookAnalysis.models.user import User
from BookAnalysis.models.user_behavior import UserBehavior
from BookAnalysis.models.user_bookshelf import UserBookshelf
from BookAnalysis.models.comment_enhanced import CommentEnhanced, CommentLike
from BookAnalysis.models.follow import Follow
from BookAnalysis.models.publisher_location import PublisherLocation

print("=" * 60)
print("测试模块导入")
print("=" * 60)

print("\n✅ User 模型导入成功")
print("✅ UserBehavior 模型导入成功")
print("✅ UserBookshelf 模型导入成功")
print("✅ CommentEnhanced 模型导入成功")
print("✅ CommentLike 模型导入成功")
print("✅ Follow 模型导入成功")
print("✅ PublisherLocation 模型导入成功")

print("\n" + "=" * 60)
print("测试 User 模型功能")
print("=" * 60)

user_model = User()

print(f"\n数据文件: {user_model._data_file}")
print(f"文件存在: {os.path.exists(user_model._data_file)}")

print("\n所有用户:")
users = user_model.get_all()
print(f"用户数量: {len(users)}")
for u in users:
    print(f"  - user_id={u['user_id']}, username='{u['username']}', password='{u['password']}'")

print("\n测试 authenticate 方法:")
test_cases = [
    ('admin', 'admin123'),
    ('reader1', 'reader123'),
    ('admin', 'wrong'),
]

for username, password in test_cases:
    user = user_model.authenticate(username, password)
    if user:
        print(f"  ✅ 认证成功: '{username}' / '{password}'")
        print(f"     user_id: {user['user_id']}")
        print(f"     role: {user['role']}")
    else:
        print(f"  ❌ 认证失败: '{username}' / '{password}'")

print("\n" + "=" * 60)
print("测试 CollaborativeFiltering 导入")
print("=" * 60)

try:
    from BookAnalysis.recommendation.collaborative_filtering import CollaborativeFiltering
    print("✅ CollaborativeFiltering 导入成功")
    
    print("\n测试 CollaborativeFiltering 初始化:")
    try:
        cf = CollaborativeFiltering()
        print("  ✅ CollaborativeFiltering 初始化成功")
    except Exception as e:
        print(f"  ❌ CollaborativeFiltering 初始化失败: {e}")
        import traceback
        traceback.print_exc()
        
except Exception as e:
    print(f"❌ CollaborativeFiltering 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
