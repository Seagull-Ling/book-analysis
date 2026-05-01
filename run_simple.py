#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys

os.environ['FLASK_ENV'] = 'development'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from BookAnalysis import create_app

app = create_app('development')

if __name__ == '__main__':
    print('=' * 60)
    print('Book Analysis System - Development Server')
    print('=' * 60)
    print('Access URLs:')
    print('  - Base Dashboard: http://localhost:5000/')
    print('  - Advanced Dashboard: http://localhost:5000/dashboard')
    print('  - API Documentation: http://localhost:5000/v1/')
    print('=' * 60)
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False, threaded=True)
