#!/usr/bin/python3
# -*- coding: utf-8 -*-
import requests
import json

print("=" * 60)
print("测试书籍详情 API")
print("=" * 60)

BASE_URL = 'http://127.0.0.1:5000'

print()
print("1. 测试获取书籍详情:")
test_book_url = 'https://book.douban.com/subject/20449829/'
try:
    response = requests.get(f'{BASE_URL}/v1/book/detail/' + requests.utils.quote(test_book_url, safe=''))
    print(f"   状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   status: {data.get('status')}")
        if data.get('status') and data.get('data'):
            book = data['data']
            print(f"   书名: {book.get('name')}")
            print(f"   作者: {book.get('author')}")
            print(f"   出版社: {book.get('publisher')}")
            print(f"   评分: {book.get('score')}")
            print(f"   页数: {book.get('pages')}")
            print(f"   价格: {book.get('price')}")
        else:
            print(f"   errMsg: {data.get('errMsg')}")
except Exception as e:
    print(f"   错误: {e}")
    import traceback
    traceback.print_exc()

print()
print("2. 测试地图 API:")
try:
    response = requests.get(f'{BASE_URL}/v1/map/province')
    print(f"   省份地图状态码: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"   status: {data.get('status')}")
        if data.get('status') and data.get('data'):
            print(f"   数据数量: {len(data['data'])}")
except Exception as e:
    print(f"   错误: {e}")

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
