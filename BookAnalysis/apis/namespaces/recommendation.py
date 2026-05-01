#!/usr/bin/python3
# -*- coding: utf-8 -*-
from flask import request, session
from flask_restx import Namespace, Resource
from ...recommendation.collaborative_filtering import CollaborativeFiltering
from ...models.user_behavior import UserBehavior
from ...extensions import redis_client

ns = Namespace('recommendation', description='个性化推荐相关接口')


@ns.route('/guess-you-like/<int:user_id>')
class GuessYouLike(Resource):
    def get(self, user_id):
        """猜你喜欢 - 基于用户的协同过滤推荐"""
        cache_key = f'guess_you_like_{user_id}'
        cached = redis_client.get(cache_key)
        
        if cached:
            return eval(cached)
        
        cf = CollaborativeFiltering()
        recommendations = cf.get_user_guess_you_like(user_id, top_n=10)
        
        result = {
            'errMsg': '',
            'status': True,
            'data': recommendations
        }
        
        redis_client.setex(cache_key, 3600, str(result))
        return result


@ns.route('/similar-books')
class SimilarBooks(Resource):
    def get(self):
        """相似书籍推荐 - 基于物品的协同过滤"""
        book_url = request.args.get('book_url', '')
        
        if not book_url:
            return {'errMsg': '缺少book_url参数', 'status': False}, 400
        
        cache_key = f'similar_books_{book_url}'
        cached = redis_client.get(cache_key)
        
        if cached:
            return eval(cached)
        
        cf = CollaborativeFiltering()
        similar_books = cf.get_similar_books(book_url, top_n=10)
        
        result = {
            'errMsg': '',
            'status': True,
            'data': similar_books
        }
        
        redis_client.setex(cache_key, 3600, str(result))
        return result


@ns.route('/behavior/add')
class AddBehavior(Resource):
    def post(self):
        """记录用户行为"""
        data = request.get_json()
        user_id = data.get('user_id')
        book_url = data.get('book_url')
        book_name = data.get('book_name', '')
        behavior_type = data.get('behavior_type', 'browse')
        
        if not user_id or not book_url:
            return {'errMsg': '缺少必要参数', 'status': False}, 400
        
        try:
            behavior = UserBehavior(user_id)
            behavior.add_behavior(user_id, book_url, book_name, behavior_type)
            
            cache_key = f'guess_you_like_{user_id}'
            redis_client.delete(cache_key)
            
            return {'errMsg': '', 'status': True, 'data': '行为记录成功'}
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/behavior/<int:user_id>')
class UserBehaviorList(Resource):
    def get(self, user_id):
        """获取用户行为记录"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        if session['role'] != 'admin' and session['user_id'] != user_id:
            return {'errMsg': '无权限查看', 'status': False}, 403
        
        limit = request.args.get('limit', 50, type=int)
        
        try:
            behavior = UserBehavior(user_id)
            behaviors = behavior.get_user_behavior(user_id, limit=limit)
            
            return {
                'errMsg': '',
                'status': True,
                'data': behaviors
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500
