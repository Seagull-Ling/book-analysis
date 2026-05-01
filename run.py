#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import sys

WIN = sys.platform.startswith('win')

try:
    from gevent import monkey
    if WIN:
        monkey.patch_all(contextvars=False)
    else:
        monkey.patch_all()
except ImportError:
    pass

from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from BookAnalysis import create_app

app = create_app(os.environ.get('FLASK_ENV', 'development'))
app.wsgi_app = ProxyFix(app.wsgi_app)

if __name__ == '__main__':
    print('=' * 60)
    print('书籍分析系统启动中...')
    print('=' * 60)
    print(f'访问地址: http://localhost:5000')
    print('=' * 60)
    print('测试账号:')
    print('  管理员: admin / admin123')
    print('  读者: reader1 / reader123')
    print('  读者: reader2 / reader123')
    print('  读者: reader3 / reader123')
    print('=' * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
