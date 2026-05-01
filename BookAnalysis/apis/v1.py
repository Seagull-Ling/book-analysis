from flask import Blueprint
from flask_restx import Api

blueprint = Blueprint('api_v1', __name__, url_prefix='/v1')

api = Api(
    blueprint,
    version='1.0',
    title='Book Analysis',
    description='Book Analysis Api'
)

from .namespaces.data import ns as ns_data
from .namespaces.user import ns as ns_user
from .namespaces.recommendation import ns as ns_recommendation
from .namespaces.bookshelf import ns as ns_bookshelf
from .namespaces.comment import ns as ns_comment
from .namespaces.map import ns as ns_map

api.add_namespace(ns_data)
api.add_namespace(ns_user)
api.add_namespace(ns_recommendation)
api.add_namespace(ns_bookshelf)
api.add_namespace(ns_comment)
api.add_namespace(ns_map)
