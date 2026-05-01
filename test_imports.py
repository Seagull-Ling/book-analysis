#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print('Testing imports...')

try:
    from BookAnalysis.analysis.multiDimensionAnalysis import MultiDimensionAnalysis
    print('  [OK] multiDimensionAnalysis')
except Exception as e:
    print(f'  [FAILED] multiDimensionAnalysis: {e}')

try:
    from BookAnalysis.analysis.trendAnalysis import TrendAnalysis
    print('  [OK] trendAnalysis')
except Exception as e:
    print(f'  [FAILED] trendAnalysis: {e}')

try:
    from BookAnalysis.analysis.authorInfluenceAnalysis import AuthorInfluenceAnalysis
    print('  [OK] authorInfluenceAnalysis')
except Exception as e:
    print(f'  [FAILED] authorInfluenceAnalysis: {e}')

try:
    from BookAnalysis.analysis.bookValueEvaluation import BookValueEvaluation
    print('  [OK] bookValueEvaluation')
except Exception as e:
    print(f'  [FAILED] bookValueEvaluation: {e}')

try:
    from BookAnalysis.apis.namespaces.data import ns
    print('  [OK] data namespace')
except Exception as e:
    print(f'  [FAILED] data namespace: {e}')

try:
    from BookAnalysis import create_app
    app = create_app('development')
    print(f'  [OK] create_app, url_map:')
    for rule in app.url_map.iter_rules():
        print(f'    - {rule}')
except Exception as e:
    import traceback
    print(f'  [FAILED] create_app: {e}')
    traceback.print_exc()

print('\nDone!')
