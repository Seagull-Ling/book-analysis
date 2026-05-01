#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("测试模块导入")
print("=" * 60)

from BookAnalysis.models.user import User
print("User 模型导入成功")

from BookAnalysis.models.user_behavior import UserBehavior
print("UserBehavior 模型导入成功")

from BookAnalysis.models.user_bookshelf import UserBookshelf
print("UserBookshelf 模型导入成功")

from BookAnalysis.models.comment_enhanced import CommentEnhanced, CommentLike
print("CommentEnhanced 模型导入成功")

from BookAnalysis.models.follow import Follow
print("Follow 模型导入成功")

from BookAnalysis.models.publisher_location import PublisherLocation
print("PublisherLocation 模型导入成功")

print()
print("=" * 60)
print("测试 User 模型功能")
print("=" * 60)

user_model = User()

print()
print("数据文件:", user_model._data_file)
print("文件存在:", os.path.exists(user_model._data_file))

print()
print("所有用户:")
users = user_model.get_all()
print("用户数量:", len(users))
for u in users:
    print("  - user_id=%s, username='%s', password='%s'" % (u['user_id'], u['username'], u['password']))

print()
print("测试 authenticate 方法:")
test_cases = [
    ('admin', 'admin123'),
    ('reader1', 'reader123'),
    ('admin', 'wrong'),
]

for username, password in test_cases:
    user = user_model.authenticate(username, password)
    if user:
        print("  [OK] 认证成功: '%s' / '%s'" % (username, password))
        print("       user_id:", user['user_id'])
        print("       role:", user['role'])
    else:
        print("  [FAIL] 认证失败: '%s' / '%s'" % (username, password))

print()
print("=" * 60)
print("测试 CollaborativeFiltering 导入")
print("=" * 60)

try:
    from BookAnalysis.recommendation.collaborative_filtering import CollaborativeFiltering
    print("CollaborativeFiltering 导入成功")
    
    print()
    print("测试 CollaborativeFiltering 初始化:")
    try:
        cf = CollaborativeFiltering()
        print("  [OK] CollaborativeFiltering 初始化成功")
    except Exception as e:
        print("  [FAIL] CollaborativeFiltering 初始化失败:", e)
        import traceback
        traceback.print_exc()
        
except Exception as e:
    print("[FAIL] CollaborativeFiltering 导入失败:", e)
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
