#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from BookAnalysis import create_app

app = create_app('development')

print('=' * 60)
print('Checking Registered Routes...')
print('=' * 60)

for rule in app.url_map.iter_rules():
    methods = ','.join(sorted(rule.methods - {'OPTIONS', 'HEAD'}))
    print(f'  {rule.endpoint:50s} -> {str(rule):40s} [{methods}]')

print('=' * 60)
print('Total routes:', len(list(app.url_map.iter_rules())))
print('=' * 60)

with app.test_client() as client:
    print('\nTesting API routes...')
    
    print('\n1. GET /')
    resp = client.get('/')
    print(f'   Status: {resp.status_code}')
    
    print('\n2. GET /dashboard')
    resp = client.get('/dashboard')
    print(f'   Status: {resp.status_code}')
    
    print('\n3. GET /v1/data/top10BookCategories')
    resp = client.get('/v1/data/top10BookCategories')
    print(f'   Status: {resp.status_code}')
    if resp.status_code == 200:
        data = resp.get_json()
        print(f'   Response: {str(data)[:200]}...')
    
    print('\n4. GET /v1/data/multiDimension/filterOptions')
    resp = client.get('/v1/data/multiDimension/filterOptions')
    print(f'   Status: {resp.status_code}')
    if resp.status_code == 200:
        data = resp.get_json()
        print(f'   Categories count: {len(data["data"]["categories"])}')
    
    print('\n5. GET /v1/data/trend/scoreTrend')
    resp = client.get('/v1/data/trend/scoreTrend')
    print(f'   Status: {resp.status_code}')
    if resp.status_code == 200:
        data = resp.get_json()
        print(f'   Years count: {len(data["data"]["years"])}')
    
    print('\n6. GET /v1/data/authorInfluence/ranking')
    resp = client.get('/v1/data/authorInfluence/ranking?top_n=3')
    print(f'   Status: {resp.status_code}')
    if resp.status_code == 200:
        data = resp.get_json()
        print(f'   Rankings count: {len(data["data"]["rankings"])}')
    
    print('\n7. GET /v1/data/bookValue/statistics')
    resp = client.get('/v1/data/bookValue/statistics')
    print(f'   Status: {resp.status_code}')
    if resp.status_code == 200:
        data = resp.get_json()
        print(f'   Total books: {data["data"]["overall"]["total_books"]}')

print('\n' + '=' * 60)
print('Route test completed!')
print('=' * 60)
