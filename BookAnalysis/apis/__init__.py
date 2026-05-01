from flask import Blueprint

apis = Blueprint('apis', __name__)

def get_api_blueprints():
    blueprints = []
    try:
        from .v1 import blueprint as api_v1
        blueprints.append(api_v1)
    except ImportError:
        from .simple_api_v2 import api as simple_api_v2
        blueprints.append(simple_api_v2)
    return blueprints
