#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = 'http://127.0.0.1:5000'

def test_book_value_apis():
    print('=' * 60)
    print('Testing Book Value APIs')
    print('=' * 60)
    
    endpoints = [
        ('Value Statistics', '/v1/data/bookValue/statistics'),
        ('Value Ranking', '/v1/data/bookValue/ranking?top_n=10'),
        ('Underrated Books', '/v1/data/bookValue/underrated?top_n=5'),
        ('Controversial Books', '/v1/data/bookValue/controversial?top_n=5'),
        ('Classic Books', '/v1/data/bookValue/classic?top_n=5'),
    ]
    
    for name, endpoint in endpoints:
        try:
            print(f'\n{name}:')
            url = f'{BASE_URL}{endpoint}'
            r = requests.get(url, timeout=30)
            print(f'  Status Code: {r.status_code}')
            
            if r.status_code == 200:
                data = r.json()
                print(f'  Response keys: {list(data.keys())}')
                
                if 'data' in data:
                    inner_data = data['data']
                    if isinstance(inner_data, dict):
                        print(f'  Inner data keys: {list(inner_data.keys())}')
                        
                        # Check for specific fields
                        if 'rankings' in inner_data:
                            print(f'  Rankings count: {len(inner_data["rankings"])}')
                            if inner_data['rankings']:
                                print(f'  First ranking: {inner_data["rankings"][0]}')
                        
                        if 'underrated_books' in inner_data:
                            print(f'  Underrated books count: {len(inner_data["underrated_books"])}')
                        
                        if 'controversial_books' in inner_data:
                            print(f'  Controversial books count: {len(inner_data["controversial_books"])}')
                        
                        if 'classic_books' in inner_data:
                            print(f'  Classic books count: {len(inner_data["classic_books"])}')
                        
                        if 'value_distribution' in inner_data:
                            print(f'  Value distribution: {inner_data["value_distribution"]}')
                        
                    elif isinstance(inner_data, list):
                        print(f'  Inner data is a list with {len(inner_data)} items')
                else:
                    print(f'  Full response: {json.dumps(data, indent=2, ensure_ascii=False)[:500]}')
                    
        except Exception as e:
            print(f'  Error: {e}')
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    test_book_value_apis()
