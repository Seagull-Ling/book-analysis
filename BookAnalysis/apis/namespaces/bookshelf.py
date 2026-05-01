#!/usr/bin/python3
# -*- coding: utf-8 -*-
from flask import request, session
from flask_restx import Namespace, Resource, fields
from ...models.user_bookshelf import UserBookshelf

ns = Namespace('bookshelf', description='个人书单和阅读进度相关接口')

book_model = ns.model('Book', {
    'book_url': fields.String(required=True, description='书籍URL'),
    'book_name': fields.String(required=True, description='书籍名称'),
    'status': fields.String(description='状态：want_to_read/reading/completed'),
    'total_pages': fields.Integer(description='总页数')
})

progress_model = ns.model('Progress', {
    'progress': fields.Integer(required=True, description='已读页数')
})


@ns.route('/add')
class AddToShelf(Resource):
    @ns.expect(book_model)
    def post(self):
        """添加书籍到书单"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        data = request.get_json()
        
        book_url = data.get('book_url')
        book_name = data.get('book_name')
        status = data.get('status', UserBookshelf.STATUS_WANT_TO_READ)
        total_pages = data.get('total_pages', 0)
        
        if not book_url or not book_name:
            return {'errMsg': '缺少必要参数', 'status': False}, 400
        
        try:
            bookshelf = UserBookshelf(user_id)
            
            existing = bookshelf.get_book_in_shelf(user_id, book_url)
            if existing:
                return {'errMsg': '该书已在书单中', 'status': False}, 400
            
            bookshelf.add_book(user_id, book_url, book_name, status, total_pages)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '添加成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/list')
class BookShelfList(Resource):
    def get(self):
        """获取用户书单"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        status = request.args.get('status')
        
        try:
            bookshelf = UserBookshelf(user_id)
            
            if status:
                books = bookshelf.get_by_status(user_id, status)
            else:
                books = bookshelf.get_user_bookshelf(user_id)
            
            return {
                'errMsg': '',
                'status': True,
                'data': books
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/progress')
class ReadingProgress(Resource):
    def get(self):
        """获取阅读进度"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        
        try:
            bookshelf = UserBookshelf(user_id)
            progress = bookshelf.get_reading_progress(user_id)
            
            return {
                'errMsg': '',
                'status': True,
                'data': progress
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/<int:bookshelf_id>/progress')
class UpdateProgress(Resource):
    @ns.expect(progress_model)
    def put(self, bookshelf_id):
        """更新阅读进度"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        data = request.get_json()
        progress = data.get('progress')
        
        if progress is None:
            return {'errMsg': '缺少进度参数', 'status': False}, 400
        
        try:
            bookshelf = UserBookshelf(user_id)
            book = bookshelf.get_by_id(bookshelf_id, 'bookshelf_id')
            
            if not book or book['user_id'] != user_id:
                return {'errMsg': '无权限修改', 'status': False}, 403
            
            bookshelf.update_progress(bookshelf_id, progress)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '进度更新成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/<int:bookshelf_id>/status')
class UpdateStatus(Resource):
    def put(self, bookshelf_id):
        """更新阅读状态"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        data = request.get_json()
        status = data.get('status')
        
        valid_statuses = [
            UserBookshelf.STATUS_WANT_TO_READ,
            UserBookshelf.STATUS_READING,
            UserBookshelf.STATUS_COMPLETED
        ]
        
        if status not in valid_statuses:
            return {'errMsg': '无效的状态值', 'status': False}, 400
        
        try:
            bookshelf = UserBookshelf(user_id)
            book = bookshelf.get_by_id(bookshelf_id, 'bookshelf_id')
            
            if not book or book['user_id'] != user_id:
                return {'errMsg': '无权限修改', 'status': False}, 403
            
            bookshelf.update_status(bookshelf_id, status)
            
            return {
                'errMsg': '',
                'status': True,
                'data': '状态更新成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500


@ns.route('/<int:bookshelf_id>')
class RemoveFromShelf(Resource):
    def delete(self, bookshelf_id):
        """从书单中移除书籍"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        user_id = session['user_id']
        
        try:
            bookshelf = UserBookshelf(user_id)
            book = bookshelf.get_by_id(bookshelf_id, 'bookshelf_id')
            
            if not book or book['user_id'] != user_id:
                return {'errMsg': '无权限删除', 'status': False}, 403
            
            bookshelf.delete(bookshelf_id, 'bookshelf_id')
            
            return {
                'errMsg': '',
                'status': True,
                'data': '移除成功'
            }
        except Exception as e:
            return {'errMsg': str(e), 'status': False}, 500
