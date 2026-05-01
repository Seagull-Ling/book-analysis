#!/usr/bin/python3
# -*- coding: utf-8 -*-
from flask import request, session
from flask_restx import Namespace, Resource, fields
from ...models.user import User

ns = Namespace('user', description='用户管理相关接口')

user_model = ns.model('User', {
    'user_id': fields.Integer(readonly=True, description='用户ID'),
    'username': fields.String(required=True, description='用户名'),
    'password': fields.String(required=True, description='密码'),
    'role': fields.String(description='角色：admin/reader'),
    'email': fields.String(description='邮箱')
})

login_model = ns.model('Login', {
    'username': fields.String(required=True, description='用户名'),
    'password': fields.String(required=True, description='密码')
})


@ns.route('/login')
class Login(Resource):
    @ns.expect(login_model)
    def post(self):
        """用户登录"""
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return {'errMsg': '用户名和密码不能为空', 'status': False}, 400
        
        user_model = User()
        user = user_model.authenticate(username, password)
        
        if user:
            user_model.update_last_login(user['user_id'])
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            return {
                'errMsg': '',
                'status': True,
                'data': {
                    'user_id': user['user_id'],
                    'username': user['username'],
                    'role': user['role'],
                    'email': user.get('email', '')
                }
            }
        else:
            return {'errMsg': '用户名或密码错误', 'status': False}, 401


@ns.route('/logout')
class Logout(Resource):
    def post(self):
        """用户登出"""
        session.clear()
        return {'errMsg': '', 'status': True, 'data': '登出成功'}


@ns.route('/register')
class Register(Resource):
    @ns.expect(user_model)
    def post(self):
        """用户注册"""
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        email = data.get('email', '')
        
        if not username or not password:
            return {'errMsg': '用户名和密码不能为空', 'status': False}, 400
        
        user_model = User()
        existing = user_model.get_by_username(username)
        if existing:
            return {'errMsg': '用户名已存在', 'status': False}, 400
        
        from datetime import datetime
        user_data = {
            'username': username,
            'password': password,
            'role': 'reader',
            'email': email,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'last_login': ''
        }
        
        user_id = user_model.create(user_data)
        
        return {
            'errMsg': '',
            'status': True,
            'data': {'user_id': user_id, 'username': username}
        }


@ns.route('/current')
class CurrentUser(Resource):
    def get(self):
        """获取当前登录用户信息"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        return {
            'errMsg': '',
            'status': True,
            'data': {
                'user_id': session.get('user_id'),
                'username': session.get('username'),
                'role': session.get('role')
            }
        }


@ns.route('/list')
class UserList(Resource):
    def get(self):
        """获取所有用户列表（管理员权限）"""
        if 'role' not in session or session['role'] != 'admin':
            return {'errMsg': '需要管理员权限', 'status': False}, 403
        
        user_model = User()
        users = user_model.get_all()
        
        return {
            'errMsg': '',
            'status': True,
            'data': users
        }


@ns.route('/readers')
class ReaderList(Resource):
    def get(self):
        """获取所有读者列表（管理员权限）"""
        if 'role' not in session or session['role'] != 'admin':
            return {'errMsg': '需要管理员权限', 'status': False}, 403
        
        user_model = User()
        readers = user_model.get_all_readers()
        
        return {
            'errMsg': '',
            'status': True,
            'data': readers
        }


@ns.route('/<int:user_id>')
class UserDetail(Resource):
    def get(self, user_id):
        """获取用户详情"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        if session['role'] != 'admin' and session['user_id'] != user_id:
            return {'errMsg': '无权限查看该用户信息', 'status': False}, 403
        
        user_model = User()
        user = user_model.get_by_id(user_id, 'user_id')
        
        if not user:
            return {'errMsg': '用户不存在', 'status': False}, 404
        
        user.pop('password', None)
        return {
            'errMsg': '',
            'status': True,
            'data': user
        }
    
    @ns.expect(user_model)
    def put(self, user_id):
        """更新用户信息"""
        if 'user_id' not in session:
            return {'errMsg': '未登录', 'status': False}, 401
        
        if session['role'] != 'admin' and session['user_id'] != user_id:
            return {'errMsg': '无权限修改该用户信息', 'status': False}, 403
        
        data = request.get_json()
        user_model = User()
        
        update_data = {}
        if 'password' in data and data['password']:
            update_data['password'] = data['password']
        if 'email' in data:
            update_data['email'] = data['email']
        if session['role'] == 'admin' and 'role' in data:
            update_data['role'] = data['role']
        
        if user_model.update(user_id, update_data, 'user_id'):
            return {'errMsg': '', 'status': True, 'data': '更新成功'}
        else:
            return {'errMsg': '更新失败', 'status': False}, 400
    
    def delete(self, user_id):
        """删除用户（管理员权限）"""
        if 'role' not in session or session['role'] != 'admin':
            return {'errMsg': '需要管理员权限', 'status': False}, 403
        
        user_model = User()
        user = user_model.get_by_id(user_id, 'user_id')
        
        if not user:
            return {'errMsg': '用户不存在', 'status': False}, 404
        
        if user['role'] == 'admin':
            return {'errMsg': '不能删除管理员', 'status': False}, 400
        
        user_model.delete(user_id, 'user_id')
        return {'errMsg': '', 'status': True, 'data': '删除成功'}
