#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("测试地图相关功能")
print("=" * 60)

print()
print("1. 测试 PublisherLocation 模型:")
from BookAnalysis.models.publisher_location import PublisherLocation

location_model = PublisherLocation()

print(f"   数据文件: {location_model._data_file}")
print(f"   文件存在: {os.path.exists(location_model._data_file)}")

try:
    print()
    print("2. 测试 get_books_by_province:")
    province_stats = location_model.get_books_by_province()
    print(f"   结果数量: {len(province_stats)}")
    if len(province_stats) > 0:
        print(f"   第一个结果: {province_stats[0]}")
        print(f"   book_count 类型: {type(province_stats[0]['book_count'])}")
    
    print()
    print("3. 测试 get_books_by_city:")
    city_stats = location_model.get_books_by_city()
    print(f"   结果数量: {len(city_stats)}")
    if len(city_stats) > 0:
        print(f"   第一个结果: {city_stats[0]}")
        print(f"   book_count 类型: {type(city_stats[0]['book_count'])}")

except Exception as e:
    print(f"   错误: {e}")
    import traceback
    traceback.print_exc()

print()
print("4. 测试 JSON 序列化:")
import json

try:
    if len(province_stats) > 0:
        json_str = json.dumps(province_stats[0])
        print(f"   json.dumps 成功: {json_str}")
except Exception as e:
    print(f"   json.dumps 错误: {e}")
    import traceback
    traceback.print_exc()

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
