#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = 'http://127.0.0.1:5000'

def test_api():
    print('=' * 60)
    print('Book Analysis System API Test')
    print('=' * 60)
    
    endpoints = [
        ('Root Path', '/'),
        ('Dashboard', '/dashboard'),
        ('API Docs', '/v1/'),
    ]
    
    all_passed = True
    
    for name, endpoint in endpoints:
        try:
            print(f'\nTesting {name}...')
            url = f'{BASE_URL}{endpoint}'
            r = requests.get(url, timeout=30)
            print(f'   URL: {url}')
            print(f'   Status Code: {r.status_code}')
            
            if r.status_code == 200:
                print(f'   [SUCCESS]')
            else:
                print(f'   [FAILED] Status code: {r.status_code}')
                all_passed = False
                
        except Exception as e:
            print(f'   [ERROR] {e}')
            all_passed = False
    
    print('\n' + '=' * 60)
    if all_passed:
        print('All Tests Passed!')
    else:
        print('Some Tests Failed!')
    print('=' * 60)

if __name__ == '__main__':
    test_api()
