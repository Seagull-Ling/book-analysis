#!/usr/bin/python3
# -*- coding: utf-8 -*-
from flask import request, session
from flask_restx import Namespace, Resource, fields
from ...models.comment_enhanced import CommentEnhanced, CommentLike
from ...models.follow import Follow

ns = Namespace('comment', description='评论系统相关接口')

comment_model = ns.model('Comment', {
    'book_url': fields.String(required=True, description='书籍URL'),
    'content': fields.String(required=True, description='评论内容'),
    'parent_comment_id': fields.Integer(description='父评论ID，用于回复')
})


@ns.route('/add')
class AddComment(Resource):
    @ns.expect(comment_model)
    def post(self):
        """发表评论或回复"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        data = request.get_json()
        
        book_url = data.get('book_url')
        content = data.get('content')
        parent_comment_id = data.get('parent_comment_id')
        
        if not book_url or not content:
            return {'errMsg': '缺少必要参数', 'status': False}, 400
        
        try:
            comment_model = CommentEnhanced()
            comment_id = comment_model.add_comment(
                user_id, book_url, content, parent_comment_id
            )
            
            return {
                'errMsg': '',
                'status': True,
                'data': {'comment_id': comment_id}
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/book/<path:book_url>')
class BookComments(Resource):
    def get(self, book_url):
        """获取书籍的评论列表"""
        try:
            comment_model = CommentEnhanced()
            comments = comment_model.get_book_comments(book_url)
            
            for comment in comments:
                if comment['parent_comment_id'] == 0:
                    comment['replies'] = comment_model.get_replies(comment['comment_id'])
                else:
                    comment['replies'] = []
            
            root_comments = [c for c in comments if c['parent_comment_id'] == 0]
            
            return {
                'errMsg': '',
                'status': True,
                'data': root_comments
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/<int:comment_id>/like')
class LikeComment(Resource):
    def post(self):
        """点赞评论"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        
        try:
            like_model = CommentLike()
            
            if like_model.has_liked(user_id, comment_id):
                return {'errMsg': '已经点赞过了', 'status': False}, 400
            
            like_model.add_like(user_id, comment_id)
            
            comment_model = CommentEnhanced()
            comment_model.increment_likes(comment_id)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '点赞成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/follow/user/<int:following_id>')
class FollowUser(Resource):
    def post(self, following_id):
        """关注用户"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        follower_id = session['user_id']
        
        if follower_id == following_id:
            return {'errMsg': '不能关注自己', 'status': False}, 400
        
        try:
            follow_model = Follow()
            
            if follow_model.is_following(follower_id, following_id, Follow.TYPE_USER):
                return {'errMsg': '已经关注了该用户', 'status': False}, 400
            
            follow_model.follow_user(follower_id, following_id)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '关注成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500
    
    def delete(self, following_id):
        """取消关注用户"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        follower_id = session['user_id']
        
        try:
            follow_model = Follow()
            follow_model.unfollow(follower_id, following_id, Follow.TYPE_USER)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '取消关注成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/follow/author/<string:author_name>')
class FollowAuthor(Resource):
    def post(self, author_name):
        """关注作者"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        follower_id = session['user_id']
        
        try:
            follow_model = Follow()
            
            if follow_model.is_following(follower_id, author_name, Follow.TYPE_AUTHOR):
                return {'errMsg': '已经关注了该作者', 'status': False}, 400
            
            follow_model.follow_author(follower_id, author_name)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '关注成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500
    
    def delete(self, author_name):
        """取消关注作者"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        follower_id = session['user_id']
        
        try:
            follow_model = Follow()
            follow_model.unfollow(follower_id, author_name, Follow.TYPE_AUTHOR)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '取消关注成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/followings')
class MyFollowings(Resource):
    def get(self):
        """获取我关注的用户和作者"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        
        try:
            follow_model = Follow()
            
            follow_users = follow_model.get_followings(user_id, Follow.TYPE_USER)
            follow_authors = follow_model.get_followings(user_id, Follow.TYPE_AUTHOR)
            
            return {
                'errMsg': '',
                'status': True,
                'data': {
                    'users': follow_users,
                    'authors': follow_authors
                }
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/followers')
class MyFollowers(Resource):
    def get(self):
        """获取关注我的用户"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        
        try:
            follow_model = Follow()
            followers = follow_model.get_followers(user_id, Follow.TYPE_USER)
            
            return {
                'errMsg': '',
                'status': True,
                'data': followers
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500
