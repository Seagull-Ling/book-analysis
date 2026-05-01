#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = 'http://127.0.0.1:5000'

def test_value_ranking_detail():
    print('=' * 60)
    print('Testing Value Ranking API in detail')
    print('=' * 60)
    
    url = f'{BASE_URL}/v1/data/bookValue/ranking?top_n=5'
    r = requests.get(url, timeout=30)
    
    print(f'Status Code: {r.status_code}')
    print(f'Content-Type: {r.headers.get("Content-Type")}')
    print(f'Content length: {len(r.text)}')
    print(f'\nResponse text (first 2000 chars):')
    print(r.text[:2000])
    print(f'\n...')
    print(f'\nResponse text (last 2000 chars):')
    print(r.text[-2000:])
    
    try:
        data = r.json()
        print(f'\nSuccessfully parsed JSON')
        print(f'Keys: {list(data.keys())}')
        
        if 'data' in data and 'rankings' in data['data']:
            print(f'\nRankings count: {len(data["data"]["rankings"])}')
            for i, item in enumerate(data['data']['rankings']):
                print(f'\nRanking {i+1}:')
                for key, value in item.items():
                    print(f'  {key}: {value} (type: {type(value).__name__})')
    except Exception as e:
        print(f'\nJSON parse error: {e}')
        
        # Try to find the problematic line
        lines = r.text.split('\n')
        for i, line in enumerate(lines):
            try:
                # Try to parse each line to see if it has issues
                if ':' in line:
                    # Check for common issues
                    if 'NaN' in line:
                        print(f'Line {i+1}: Contains NaN - {line[:100]}')
                    if 'Infinity' in line:
                        print(f'Line {i+1}: Contains Infinity - {line[:100]}')
            except:
                pass

if __name__ == '__main__':
    test_value_ranking_detail()
