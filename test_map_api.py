#!/usr/bin/python3
# -*- coding: utf-8 -*-
import requests
import json

print("=" * 60)
print("测试地图 API")
print("=" * 60)

BASE_URL = 'http://127.0.0.1:5000'

print()
print("1. 测试省份地图 API:")
try:
    response = requests.get(f'{BASE_URL}/v1/map/province')
    print(f"   状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   status: {data.get('status')}")
        if data.get('status') and data.get('data'):
            print(f"   数据数量: {len(data['data'])}")
            if len(data['data']) > 0:
                print(f"   第一个数据: {data['data'][0]}")
        else:
            print(f"   errMsg: {data.get('errMsg')}")
except Exception as e:
    print(f"   错误: {e}")

print()
print("2. 测试城市地图 API:")
try:
    response = requests.get(f'{BASE_URL}/v1/map/city')
    print(f"   状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   status: {data.get('status')}")
        if data.get('status') and data.get('data'):
            print(f"   数据数量: {len(data['data'])}")
            if len(data['data']) > 0:
                print(f"   第一个数据: {data['data'][0]}")
        else:
            print(f"   errMsg: {data.get('errMsg')}")
except Exception as e:
    print(f"   错误: {e}")

print()
print("3. 测试推荐 API:")
try:
    response = requests.get(f'{BASE_URL}/v1/recommendation/guess-you-like/2')
    print(f"   状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   status: {data.get('status')}")
        if data.get('status') and data.get('data'):
            print(f"   数据数量: {len(data['data'])}")
            if len(data['data']) > 0:
                print(f"   第一个数据: {data['data'][0]}")
        else:
            print(f"   errMsg: {data.get('errMsg')}")
except Exception as e:
    print(f"   错误: {e}")

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
