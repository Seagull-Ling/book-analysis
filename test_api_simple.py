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
        ('Base: Top10 Categories', '/v1/data/top10BookCategories'),
        ('Multi-Dimension: Filter Options', '/v1/data/multiDimension/filterOptions'),
        ('Multi-Dimension: Category Distribution', '/v1/data/multiDimension/categoryDistribution'),
        ('Trend: Score Trend', '/v1/data/trend/scoreTrend'),
        ('Trend: Category Growth', '/v1/data/trend/categoryGrowth'),
        ('Author Influence: Ranking', '/v1/data/authorInfluence/ranking?top_n=5'),
        ('Author Influence: Network', '/v1/data/authorInfluence/network?top_n=10'),
        ('Book Value: Statistics', '/v1/data/bookValue/statistics'),
        ('Book Value: Ranking', '/v1/data/bookValue/ranking?top_n=5'),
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
                data = r.json()
                if 'errMsg' in data:
                    print(f'   Error: {data["errMsg"]}')
                    all_passed = False
                else:
                    print(f'   [SUCCESS] Data received: {str(data)[:150]}...')
            else:
                print(f'   [FAILED] Status code: {r.status_code}')
                all_passed = False
                
        except Exception as e:
            print(f'   [ERROR] {e}')
            all_passed = False
    
    print('\n' + '=' * 60)
    if all_passed:
        print('All API Tests Passed!')
    else:
        print('Some Tests Failed!')
    print('=' * 60)
    
    print('\nAccess URLs:')
    print(f'  - Base Dashboard: {BASE_URL}/')
    print(f'  - Advanced Dashboard: {BASE_URL}/dashboard')
    print(f'  - API Documentation: {BASE_URL}/v1/')

if __name__ == '__main__':
    test_api()
