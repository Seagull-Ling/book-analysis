#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import sys

WIN = sys.platform.startswith('win')
if WIN:
    from gevent import monkey
    monkey.patch_all(contextvars=False)
else:
    from gevent import monkey
    monkey.patch_all()

os.environ['FLASK_ENV'] = 'development'

from BookAnalysis import create_app

app = create_app('development')

if __name__ == '__main__':
    print('=' * 60)
    print('图书分析系统 - 开发服务器')
    print('=' * 60)
    print('访问地址:')
    print('  - 基础仪表盘: http://localhost:5000/')
    print('  - 高级仪表盘: http://localhost:5000/dashboard')
    print('  - API文档: http://localhost:5000/v1/')
    print('=' * 60)
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
