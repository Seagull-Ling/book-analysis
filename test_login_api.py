#!/usr/bin/python3
# -*- coding: utf-8 -*-
import requests
import json

print("=" * 60)
print("测试登录 API")
print("=" * 60)

BASE_URL = 'http://127.0.0.1:5000'

print()
print("1. 测试 admin 账户登录:")
response = requests.post(f'{BASE_URL}/v1/user/login', json={
    'username': 'admin',
    'password': 'admin123'
})
print(f"   状态码: {response.status_code}")
print(f"   响应: {response.text}")

print()
print("2. 测试 reader1 账户登录:")
response = requests.post(f'{BASE_URL}/v1/user/login', json={
    'username': 'reader1',
    'password': 'reader123'
})
print(f"   状态码: {response.status_code}")
print(f"   响应: {response.text}")

print()
print("3. 测试错误密码:")
response = requests.post(f'{BASE_URL}/v1/user/login', json={
    'username': 'admin',
    'password': 'wrongpassword'
})
print(f"   状态码: {response.status_code}")
print(f"   响应: {response.text}")

print()
print("4. 测试空用户名和密码:")
response = requests.post(f'{BASE_URL}/v1/user/login', json={
    'username': '',
    'password': ''
})
print(f"   状态码: {response.status_code}")
print(f"   响应: {response.text}")

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
