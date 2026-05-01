#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

os.environ['FLASK_ENV'] = 'development'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from BookAnalysis import create_app

print('Creating app...')
app = create_app('development')

print('\nRegistered routes:')
for rule in sorted(app.url_map.iter_rules(), key=lambda r: str(r)):
    print(f'  - {rule}')

print('\nTotal routes:', len(list(app.url_map.iter_rules())))

# Test the app directly using test client
print('\nTesting app with test client...')
client = app.test_client()

test_endpoints = [
    '/',
    '/dashboard',
    '/v1/',
    '/v1/data/top10BookCategories',
    '/v1/data/multiDimension/filterOptions',
]

for endpoint in test_endpoints:
    try:
        response = client.get(endpoint)
        print(f'  GET {endpoint}: {response.status_code}')
        if response.status_code == 200:
            try:
                data = response.get_json()
                if data:
                    print(f'    JSON response: {str(data)[:100]}...')
            except:
                print(f'    Text response, length: {len(response.get_data())}')
    except Exception as e:
        print(f'  GET {endpoint}: ERROR - {e}')
