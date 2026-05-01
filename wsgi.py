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

import os
from werkzeug.middleware.proxy_fix import ProxyFix

from BookAnalysis import create_app

app = create_app(os.environ.get('FLASK_ENV', 'development'))
app.wsgi_app = ProxyFix(app.wsgi_app)