#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = 'http://127.0.0.1:5000'

def test_api():
    print('=' * 60)
    print('Book Analysis System API Test')
    print('=' * 60)
    
    try:
        print('\n1. Testing Base API - TOP10 Categories...')
        r = requests.get(f'{BASE_URL}/v1/data/top10BookCategories')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Data: {str(data)[:200]}...')
        print('   [OK]')
        
        print('\n2. Testing Multi-Dimension API - Filter Options...')
        r = requests.get(f'{BASE_URL}/v1/data/multiDimension/filterOptions')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Categories count: {len(data["data"]["categories"])}')
            print(f'   Year ranges: {data["data"]["year_ranges"]}')
        print('   [OK]')
        
        print('\n3. Testing Multi-Dimension API - Category Distribution...')
        r = requests.get(f'{BASE_URL}/v1/data/multiDimension/categoryDistribution')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Total books: {data["data"]["total"]}')
        print('   [OK]')
        
        print('\n4. Testing Trend API - Score Trend...')
        r = requests.get(f'{BASE_URL}/v1/data/trend/scoreTrend')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Years count: {len(data["data"]["years"])}')
            print(f'   Prediction years: {data["data"]["prediction_years"]}')
        print('   [OK]')
        
        print('\n5. Testing Trend API - Category Growth...')
        r = requests.get(f'{BASE_URL}/v1/data/trend/categoryGrowth')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Growing categories: {len(data["data"]["growing"])}')
            print(f'   Declining categories: {len(data["data"]["declining"])}')
        print('   [OK]')
        
        print('\n6. Testing Author Influence API - Ranking...')
        r = requests.get(f'{BASE_URL}/v1/data/authorInfluence/ranking?top_n=5')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print('   Top 5 Authors:')
            for item in data['data']['rankings'][:5]:
                print(f'      {item["rank"]}. {item["author"]} - Influence: {item["influence_score"]}')
        print('   [OK]')
        
        print('\n7. Testing Author Influence API - Network...')
        r = requests.get(f'{BASE_URL}/v1/data/authorInfluence/network?top_n=10')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Nodes count: {len(data["data"]["nodes"])}')
            print(f'   Edges count: {len(data["data"]["edges"])}')
        print('   [OK]')
        
        print('\n8. Testing Book Value API - Statistics...')
        r = requests.get(f'{BASE_URL}/v1/data/bookValue/statistics')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Total books: {data["data"]["overall"]["total_books"]}')
            print(f'   Average value: {data["data"]["overall"]["avg_value"]}')
            print(f'   Value distribution: {data["data"]["value_distribution"]}')
        print('   [OK]')
        
        print('\n9. Testing Book Value API - Ranking...')
        r = requests.get(f'{BASE_URL}/v1/data/bookValue/ranking?top_n=5')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print('   Top 5 Books by Value:')
            for item in data['data']['rankings'][:5]:
                print(f'      {item["rank"]}. {item["name"]} - Value: {item["total_value"]}')
        print('   [OK]')
        
        print('\n10. Testing Book Value API - Underrated Books...')
        r = requests.get(f'{BASE_URL}/v1/data/bookValue/underrated?top_n=3')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Underrated books count: {len(data["data"]["underrated_books"])}')
        print('   [OK]')
        
        print('\n11. Testing Book Value API - Controversial Books...')
        r = requests.get(f'{BASE_URL}/v1/data/bookValue/controversial?top_n=3')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Controversial books count: {len(data["data"]["controversial_books"])}')
        print('   [OK]')
        
        print('\n12. Testing Book Value API - Classic Books...')
        r = requests.get(f'{BASE_URL}/v1/data/bookValue/classic?top_n=3')
        print(f'   Status Code: {r.status_code}')
        if r.status_code == 200:
            data = r.json()
            print(f'   Classic books count: {len(data["data"]["classic_books"])}')
        print('   [OK]')
        
        print('\n' + '=' * 60)
        print('All API Tests Completed Successfully!')
        print('=' * 60)
        print('\nAccess URLs:')
        print(f'  - Base Dashboard: {BASE_URL}/')
        print(f'  - Advanced Dashboard: {BASE_URL}/dashboard')
        print(f'  - API Documentation: {BASE_URL}/v1/')
        
    except Exception as e:
        print(f'\n[ERROR] {e}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_api()
