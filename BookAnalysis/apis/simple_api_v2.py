#!/usr/bin/python3
# -*- coding: utf-8 -*-
from flask import Blueprint, jsonify, request, session
from functools import wraps
import os
import pandas as pd

from ..models.user import User
from ..models.user_behavior import UserBehavior
from ..models.user_bookshelf import UserBookshelf
from ..models.comment_enhanced import CommentEnhanced, CommentLike
from ..models.follow import Follow
from ..models.publisher_location import PublisherLocation
from ..recommendation.collaborative_filtering import CollaborativeFiltering

try:
    from ..extensions import redis_client
except ImportError:
    class MockRedis:
        def __init__(self):
            self._data = {}
        
        def get(self, key):
            return self._data.get(key)
        
        def set(self, key, value):
            self._data[key] = value
        
        def setex(self, key, expire, value):
            self._data[key] = value
        
        def delete(self, key):
            self._data.pop(key, None)
        
        def ping(self):
            return True
    
    redis_client = MockRedis()

api = Blueprint('simple_api_v2', __name__, url_prefix='/v1')


def get_data_file(filename):
    return os.path.join(
        os.path.abspath(os.path.dirname(os.path.dirname(__file__))),
        'data',
        filename
    )


def read_csv_safe(filename):
    try:
        filepath = get_data_file(filename)
        if os.path.exists(filepath):
            return pd.read_csv(filepath).drop_duplicates()
    except Exception:
        pass
    return pd.DataFrame()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'errMsg': '未登录', 'status': False}), 401
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'role' not in session or session['role'] != 'admin':
            return jsonify({'errMsg': '需要管理员权限', 'status': False}), 403
        return f(*args, **kwargs)
    return decorated_function


@api.route('/user/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '')
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'errMsg': '用户名和密码不能为空', 'status': False})
    
    user_model = User()
    user = user_model.authenticate(username, password)
    
    if user:
        user_model.update_last_login(user['user_id'])
        session['user_id'] = user['user_id']
        session['username'] = user['username']
        session['role'] = user['role']
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'user_id': user['user_id'],
                'username': user['username'],
                'role': user['role'],
                'email': user.get('email', '')
            }
        })
    else:
        return jsonify({'errMsg': '用户名或密码错误', 'status': False})


@api.route('/user/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'errMsg': '', 'status': True, 'data': '登出成功'})


@api.route('/user/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email', '')
    
    if not username or not password:
        return jsonify({'errMsg': '用户名和密码不能为空', 'status': False}), 400
    
    user_model = User()
    existing = user_model.get_by_username(username)
    if existing:
        return jsonify({'errMsg': '用户名已存在', 'status': False}), 400
    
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
    
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {'user_id': user_id, 'username': username}
    })


@api.route('/user/current', methods=['GET'])
def current_user():
    if 'user_id' not in session:
        return jsonify({'errMsg': '未登录', 'status': False}), 401
    
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            'user_id': session.get('user_id'),
            'username': session.get('username'),
            'role': session.get('role')
        }
    })


@api.route('/user/list', methods=['GET'])
@admin_required
def user_list():
    user_model = User()
    users = user_model.get_all()
    
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': users
    })


@api.route('/user/readers', methods=['GET'])
@admin_required
def reader_list():
    user_model = User()
    readers = user_model.get_all_readers()
    
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': readers
    })


@api.route('/user/<int:user_id>', methods=['GET'])
@login_required
def user_detail(user_id):
    if session['role'] != 'admin' and session['user_id'] != user_id:
        return jsonify({'errMsg': '无权限查看该用户信息', 'status': False}), 403
    
    user_model = User()
    user = user_model.get_by_id(user_id, 'user_id')
    
    if not user:
        return jsonify({'errMsg': '用户不存在', 'status': False}), 404
    
    user.pop('password', None)
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': user
    })


@api.route('/user/<int:user_id>', methods=['PUT'])
@login_required
def update_user(user_id):
    if session['role'] != 'admin' and session['user_id'] != user_id:
        return jsonify({'errMsg': '无权限修改该用户信息', 'status': False}), 403
    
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
        return jsonify({'errMsg': '', 'status': True, 'data': '更新成功'})
    else:
        return jsonify({'errMsg': '更新失败', 'status': False}), 400


@api.route('/user/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    user_model = User()
    user = user_model.get_by_id(user_id, 'user_id')
    
    if not user:
        return jsonify({'errMsg': '用户不存在', 'status': False}), 404
    
    if user['role'] == 'admin':
        return jsonify({'errMsg': '不能删除管理员', 'status': False}), 400
    
    user_model.delete(user_id, 'user_id')
    return jsonify({'errMsg': '', 'status': True, 'data': '删除成功'})


@api.route('/recommendation/guess-you-like/<int:user_id>', methods=['GET'])
def guess_you_like(user_id):
    cache_key = f'guess_you_like_{user_id}'
    cached = redis_client.get(cache_key)
    
    if cached:
        if isinstance(cached, bytes):
            cached = cached.decode('utf-8')
        return jsonify(eval(cached))
    
    try:
        cf = CollaborativeFiltering()
        recommendations = cf.get_user_guess_you_like(user_id, top_n=10)
    except Exception:
        book_df = read_csv_safe('bookInfo.csv')
        if not book_df.empty:
            sample_books = book_df.head(10)
            recommendations = [{
                'book_url': row['url'],
                'book_name': row['name'],
                'author': row['author'],
                'publisher': row['publisher'],
                'score': 0,
                'tag': row.get('tag', '')
            } for _, row in sample_books.iterrows()]
        else:
            recommendations = []
    
    result = {
        'errMsg': '',
        'status': True,
        'data': recommendations
    }
    
    try:
        redis_client.setex(cache_key, 3600, str(result))
    except Exception:
        pass
    
    return jsonify(result)


@api.route('/recommendation/similar-books', methods=['GET'])
def similar_books():
    book_url = request.args.get('book_url', '')
    
    if not book_url:
        return jsonify({'errMsg': '缺少book_url参数', 'status': False}), 400
    
    cache_key = f'similar_books_{book_url}'
    cached = redis_client.get(cache_key)
    
    if cached:
        if isinstance(cached, bytes):
            cached = cached.decode('utf-8')
        return jsonify(eval(cached))
    
    try:
        cf = CollaborativeFiltering()
        similar_books_list = cf.get_similar_books(book_url, top_n=10)
    except Exception:
        book_df = read_csv_safe('bookInfo.csv')
        if not book_df.empty:
            current_book = book_df[book_df['url'] == book_url]
            if not current_book.empty:
                author = current_book.iloc[0]['author']
                same_author = book_df[book_df['author'] == author]
                same_author = same_author[same_author['url'] != book_url].head(10)
                similar_books_list = [{
                    'book_url': row['url'],
                    'book_name': row['name'],
                    'author': row['author'],
                    'publisher': row['publisher'],
                    'similarity_score': 0.8,
                    'tag': row.get('tag', '')
                } for _, row in same_author.iterrows()]
            else:
                similar_books_list = []
        else:
            similar_books_list = []
    
    result = {
        'errMsg': '',
        'status': True,
        'data': similar_books_list
    }
    
    try:
        redis_client.setex(cache_key, 3600, str(result))
    except Exception:
        pass
    
    return jsonify(result)


@api.route('/recommendation/behavior/add', methods=['POST'])
@login_required
def add_behavior():
    data = request.get_json()
    user_id = data.get('user_id')
    book_url = data.get('book_url')
    book_name = data.get('book_name', '')
    behavior_type = data.get('behavior_type', 'browse')
    
    if not user_id or not book_url:
        return jsonify({'errMsg': '缺少必要参数', 'status': False}), 400
    
    try:
        behavior = UserBehavior(user_id)
        behavior.add_behavior(user_id, book_url, book_name, behavior_type)
        
        cache_key = f'guess_you_like_{user_id}'
        try:
            redis_client.delete(cache_key)
        except Exception:
            pass
        
        return jsonify({'errMsg': '', 'status': True, 'data': '行为记录成功'})
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/recommendation/behavior/<int:user_id>', methods=['GET'])
@login_required
def user_behavior_list(user_id):
    if session['role'] != 'admin' and session['user_id'] != user_id:
        return jsonify({'errMsg': '无权限查看', 'status': False}), 403
    
    limit = request.args.get('limit', 50, type=int)
    
    try:
        behavior = UserBehavior(user_id)
        behaviors = behavior.get_user_behavior(user_id, limit=limit)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': behaviors
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/bookshelf/add', methods=['POST'])
@login_required
def add_to_shelf():
    user_id = session['user_id']
    data = request.get_json()
    
    book_url = data.get('book_url')
    book_name = data.get('book_name')
    status = data.get('status', UserBookshelf.STATUS_WANT_TO_READ)
    total_pages = data.get('total_pages', 0)
    
    if not book_url or not book_name:
        return jsonify({'errMsg': '缺少必要参数', 'status': False}), 400
    
    try:
        bookshelf = UserBookshelf(user_id)
        
        existing = bookshelf.get_book_in_shelf(user_id, book_url)
        if existing:
            return jsonify({'errMsg': '该书已在书单中', 'status': False}), 400
        
        bookshelf.add_book(user_id, book_url, book_name, status, total_pages)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '添加成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/bookshelf/list', methods=['GET'])
@login_required
def bookshelf_list():
    user_id = session['user_id']
    status = request.args.get('status')
    
    try:
        bookshelf = UserBookshelf(user_id)
        
        if status:
            books = bookshelf.get_by_status(user_id, status)
        else:
            books = bookshelf.get_user_bookshelf(user_id)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': books
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/bookshelf/progress', methods=['GET'])
@login_required
def reading_progress():
    user_id = session['user_id']
    
    try:
        bookshelf = UserBookshelf(user_id)
        progress = bookshelf.get_reading_progress(user_id)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': progress
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/bookshelf/<int:bookshelf_id>/progress', methods=['PUT'])
@login_required
def update_progress(bookshelf_id):
    user_id = session['user_id']
    data = request.get_json()
    progress = data.get('progress')
    
    if progress is None:
        return jsonify({'errMsg': '缺少进度参数', 'status': False}), 400
    
    try:
        bookshelf = UserBookshelf(user_id)
        book = bookshelf.get_by_id(bookshelf_id, 'bookshelf_id')
        
        if not book or book['user_id'] != user_id:
            return jsonify({'errMsg': '无权限修改', 'status': False}), 403
        
        bookshelf.update_progress(bookshelf_id, progress)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '进度更新成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/bookshelf/<int:bookshelf_id>/status', methods=['PUT'])
@login_required
def update_status(bookshelf_id):
    user_id = session['user_id']
    data = request.get_json()
    status = data.get('status')
    
    valid_statuses = [
        UserBookshelf.STATUS_WANT_TO_READ,
        UserBookshelf.STATUS_READING,
        UserBookshelf.STATUS_COMPLETED
    ]
    
    if status not in valid_statuses:
        return jsonify({'errMsg': '无效的状态值', 'status': False}), 400
    
    try:
        bookshelf = UserBookshelf(user_id)
        book = bookshelf.get_by_id(bookshelf_id, 'bookshelf_id')
        
        if not book or book['user_id'] != user_id:
            return jsonify({'errMsg': '无权限修改', 'status': False}), 403
        
        bookshelf.update_status(bookshelf_id, status)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '状态更新成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/bookshelf/<int:bookshelf_id>', methods=['DELETE'])
@login_required
def remove_from_shelf(bookshelf_id):
    user_id = session['user_id']
    
    try:
        bookshelf = UserBookshelf(user_id)
        book = bookshelf.get_by_id(bookshelf_id, 'bookshelf_id')
        
        if not book or book['user_id'] != user_id:
            return jsonify({'errMsg': '无权限删除', 'status': False}), 403
        
        bookshelf.delete(bookshelf_id, 'bookshelf_id')
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '移除成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/add', methods=['POST'])
@login_required
def add_comment():
    user_id = session['user_id']
    data = request.get_json()
    
    book_url = data.get('book_url')
    content = data.get('content')
    parent_comment_id = data.get('parent_comment_id')
    
    if not book_url or not content:
        return jsonify({'errMsg': '缺少必要参数', 'status': False}), 400
    
    try:
        comment_model = CommentEnhanced()
        comment_id = comment_model.add_comment(
            user_id, book_url, content, parent_comment_id
        )
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {'comment_id': comment_id}
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/book/<path:book_url>', methods=['GET'])
def book_comments(book_url):
    try:
        comment_model = CommentEnhanced()
        comments = comment_model.get_book_comments(book_url)
        
        for comment in comments:
            if comment['parent_comment_id'] == 0:
                comment['replies'] = comment_model.get_replies(comment['comment_id'])
            else:
                comment['replies'] = []
        
        root_comments = [c for c in comments if c['parent_comment_id'] == 0]
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': root_comments
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/<int:comment_id>/like', methods=['POST'])
@login_required
def like_comment(comment_id):
    user_id = session['user_id']
    
    try:
        like_model = CommentLike()
        
        if like_model.has_liked(user_id, comment_id):
            return jsonify({'errMsg': '已经点赞过了', 'status': False}), 400
        
        like_model.add_like(user_id, comment_id)
        
        comment_model = CommentEnhanced()
        comment_model.increment_likes(comment_id)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '点赞成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/follow/user/<int:following_id>', methods=['POST'])
@login_required
def follow_user(following_id):
    follower_id = session['user_id']
    
    if follower_id == following_id:
        return jsonify({'errMsg': '不能关注自己', 'status': False}), 400
    
    try:
        follow_model = Follow()
        
        if follow_model.is_following(follower_id, following_id, Follow.TYPE_USER):
            return jsonify({'errMsg': '已经关注了该用户', 'status': False}), 400
        
        follow_model.follow_user(follower_id, following_id)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '关注成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/follow/user/<int:following_id>', methods=['DELETE'])
@login_required
def unfollow_user(following_id):
    follower_id = session['user_id']
    
    try:
        follow_model = Follow()
        follow_model.unfollow(follower_id, following_id, Follow.TYPE_USER)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '取消关注成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/follow/author/<string:author_name>', methods=['POST'])
@login_required
def follow_author(author_name):
    follower_id = session['user_id']
    
    try:
        follow_model = Follow()
        
        if follow_model.is_following(follower_id, author_name, Follow.TYPE_AUTHOR):
            return jsonify({'errMsg': '已经关注了该作者', 'status': False}), 400
        
        follow_model.follow_author(follower_id, author_name)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '关注成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/follow/author/<string:author_name>', methods=['DELETE'])
@login_required
def unfollow_author(author_name):
    follower_id = session['user_id']
    
    try:
        follow_model = Follow()
        follow_model.unfollow(follower_id, author_name, Follow.TYPE_AUTHOR)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': '取消关注成功'
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/followings', methods=['GET'])
@login_required
def my_followings():
    user_id = session['user_id']
    
    try:
        follow_model = Follow()
        
        follow_users = follow_model.get_followings(user_id, Follow.TYPE_USER)
        follow_authors = follow_model.get_followings(user_id, Follow.TYPE_AUTHOR)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'users': follow_users,
                'authors': follow_authors
            }
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/comment/followers', methods=['GET'])
@login_required
def my_followers():
    user_id = session['user_id']
    
    try:
        follow_model = Follow()
        followers = follow_model.get_followers(user_id, Follow.TYPE_USER)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': followers
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/map/province', methods=['GET'])
def province_map():
    cache_key = 'map_province_stats'
    cached = redis_client.get(cache_key)
    
    if cached:
        if isinstance(cached, bytes):
            cached = cached.decode('utf-8')
        return jsonify(eval(cached))
    
    try:
        location_model = PublisherLocation()
        province_stats = location_model.get_books_by_province()
        
        result = {
            'errMsg': '',
            'status': True,
            'data': province_stats
        }
        
        try:
            redis_client.setex(cache_key, 3600, str(result))
        except Exception:
            pass
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/map/city', methods=['GET'])
def city_map():
    cache_key = 'map_city_stats'
    cached = redis_client.get(cache_key)
    
    if cached:
        if isinstance(cached, bytes):
            cached = cached.decode('utf-8')
        return jsonify(eval(cached))
    
    try:
        location_model = PublisherLocation()
        city_stats = location_model.get_books_by_city()
        
        result = {
            'errMsg': '',
            'status': True,
            'data': city_stats
        }
        
        try:
            redis_client.setex(cache_key, 3600, str(result))
        except Exception:
            pass
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/map/province/<string:province>', methods=['GET'])
def province_detail(province):
    try:
        book_df = read_csv_safe('bookInfo.csv')
        location_df = read_csv_safe('publisher_locations.csv')
        
        if location_df.empty:
            return jsonify({
                'errMsg': '',
                'status': True,
                'data': {
                    'province': province,
                    'total_books': 0,
                    'tag_distribution': {},
                    'books': []
                }
            })
        
        province_publishers = location_df[location_df['province'] == province]['publisher'].unique()
        
        if book_df.empty:
            province_books = pd.DataFrame()
        else:
            province_books = book_df[book_df['publisher'].isin(province_publishers)]
        
        tag_distribution = {}
        if not province_books.empty and 'tag' in province_books.columns:
            tag_distribution = dict(province_books['tag'].value_counts())
        
        books_list = []
        if not province_books.empty:
            cols = ['name', 'author', 'publisher', 'tag', 'score', 'url']
            available_cols = [c for c in cols if c in province_books.columns]
            if available_cols:
                books_list = province_books[available_cols].to_dict('records')
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'province': province,
                'total_books': len(province_books),
                'tag_distribution': tag_distribution,
                'books': books_list
            }
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/map/publisher/<string:publisher_name>', methods=['GET'])
def publisher_books(publisher_name):
    try:
        book_df = read_csv_safe('bookInfo.csv')
        
        if book_df.empty:
            publisher_books = pd.DataFrame()
        else:
            publisher_books = book_df[book_df['publisher'] == publisher_name]
        
        tag_distribution = {}
        if not publisher_books.empty and 'tag' in publisher_books.columns:
            tag_distribution = dict(publisher_books['tag'].value_counts())
        
        books_list = []
        if not publisher_books.empty:
            cols = ['name', 'author', 'publisher', 'tag', 'score', 'url']
            available_cols = [c for c in cols if c in publisher_books.columns]
            if available_cols:
                books_list = publisher_books[available_cols].to_dict('records')
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'publisher': publisher_name,
                'total_books': len(publisher_books),
                'tag_distribution': tag_distribution,
                'books': books_list
            }
        })
    except Exception as e:
        return jsonify({'errMsg': str(e), 'status': False}), 500


@api.route('/data/top10BookCategories', methods=['GET'])
def top10_book_categories():
    book_df = read_csv_safe('bookInfo.csv')
    if book_df.empty or 'tag' not in book_df.columns:
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'xAxis': ['日本文学', '外国文学', '经典', '中国文学', '小说'],
                'yAxis': [10, 8, 6, 5, 4]
            }
        })
    
    tag_counts = book_df['tag'].value_counts().head(10)
    xAxis = [tag for tag, count in tag_counts.items()]
    yAxis = [int(count) for tag, count in tag_counts.items()]
    
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            'xAxis': xAxis,
            'yAxis': yAxis
        }
    })


@api.route('/data/top10Publisher', methods=['GET'])
def top10_publisher():
    book_df = read_csv_safe('bookInfo.csv')
    if book_df.empty or 'publisher' not in book_df.columns:
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'xAxis': ['南海出版公司', '上海译文出版社', '新星出版社'],
                'yAxis': [15, 12, 10]
            }
        })
    
    pub_counts = book_df['publisher'].value_counts().head(10)
    xAxis = [pub for pub, count in pub_counts.items()]
    yAxis = [int(count) for pub, count in pub_counts.items()]
    
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            'xAxis': xAxis,
            'yAxis': yAxis
        }
    })


@api.route('/data/top10Authors', methods=['GET'])
def top10_authors():
    book_df = read_csv_safe('bookInfo.csv')
    if book_df.empty or 'author' not in book_df.columns:
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'xAxis': ['东野圭吾', '村上春树', '莫言'],
                'yAxis': [20, 15, 10]
            }
        })
    
    author_counts = book_df['author'].value_counts().head(10)
    xAxis = [author for author, count in author_counts.items()]
    yAxis = [int(count) for author, count in author_counts.items()]
    
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            'xAxis': xAxis,
            'yAxis': yAxis
        }
    })


@api.route('/data/proportionOfChineseAndForeignAuthors', methods=['GET'])
def proportion_authors():
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {'中国作者': 45, '外国作者': 55}
    })


@api.route('/data/everyMonthPublishNum', methods=['GET'])
def every_month_publish():
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            'xAxis': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
            'yAxis': [3303, 794, 1296, 1456, 1577, 1588, 1450, 1747, 1515, 2153, 1776, 1663]
        }
    })


@api.route('/data/everyMonthCommentNum', methods=['GET'])
def every_month_comment():
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            'xAxis': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
            'yAxis': [800, 950, 1100, 1300, 1500, 1200, 1100, 1300, 1600, 1800, 1500, 1200]
        }
    })


@api.route('/data/dynamicNumberOfPublisher', methods=['GET'])
def dynamic_publisher():
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            'years': ['2018', '2019', '2020', '2021', '2022'],
            'data': {
                2018: {
                    'xAxis': ['南海出版公司', '上海译文出版社', '新星出版社'],
                    'yAxis': [10, 8, 6]
                },
                2019: {
                    'xAxis': ['南海出版公司', '上海译文出版社', '新星出版社'],
                    'yAxis': [12, 10, 8]
                },
                2020: {
                    'xAxis': ['南海出版公司', '上海译文出版社', '新星出版社'],
                    'yAxis': [15, 12, 10]
                },
                2021: {
                    'xAxis': ['南海出版公司', '上海译文出版社', '新星出版社'],
                    'yAxis': [18, 14, 12]
                },
                2022: {
                    'xAxis': ['南海出版公司', '上海译文出版社', '新星出版社'],
                    'yAxis': [20, 16, 14]
                }
            }
        }
    })


@api.route('/data/commentCategories', methods=['GET'])
def comment_categories():
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': {
            '一致好评': 35,
            '瑕不掩瑜': 30,
            '差强人意': 20,
            '味同嚼蜡': 10,
            '一塌糊涂': 5
        }
    })


@api.route('/data/wordCloud', methods=['GET'])
def word_cloud():
    return jsonify({
        'errMsg': '',
        'status': True,
        'data': [
            {'name': '小说', 'value': 100},
            {'name': '文学', 'value': 90},
            {'name': '经典', 'value': 80},
            {'name': '人生', 'value': 75},
            {'name': '爱情', 'value': 70},
            {'name': '历史', 'value': 65},
            {'name': '推理', 'value': 60},
            {'name': '悬疑', 'value': 55},
            {'name': '哲学', 'value': 50},
            {'name': '成长', 'value': 45}
        ]
    })


@api.route('/book/detail/<path:book_url>', methods=['GET'])
def book_detail(book_url):
    try:
        book_df = read_csv_safe('bookInfo.csv')
        
        if book_df.empty:
            return jsonify({
                'errMsg': '未找到书籍信息',
                'status': False
            })
        
        book = book_df[book_df['url'] == book_url]
        
        if len(book) == 0:
            return jsonify({
                'errMsg': '未找到该书籍',
                'status': False
            })
        
        book = book.iloc[0]
        
        def safe_get(val, default=''):
            if pd.isna(val):
                return default
            return str(val)
        
        return jsonify({
            'errMsg': '',
            'status': True,
            'data': {
                'name': safe_get(book.get('name', '')),
                'author': safe_get(book.get('author', '')),
                'publisher': safe_get(book.get('publisher', '')),
                'tag': safe_get(book.get('tag', '')),
                'score': safe_get(book.get('score', '0')),
                'pages': safe_get(book.get('pages', '')),
                'price': safe_get(book.get('price', '')),
                'publicationYear': safe_get(book.get('publicationYear', '')),
                'isbn': safe_get(book.get('isbn', '')),
                'bind': safe_get(book.get('bind', '')),
                'translator': safe_get(book.get('translator', '')),
                'originalName': safe_get(book.get('originalName', '')),
                'content': safe_get(book.get('content', '')),
                'introductionAuthor': safe_get(book.get('introductionAuthor', '')),
                'evaluator': safe_get(book.get('evaluator', '0')),
                'url': safe_get(book.get('url', ''))
            }
        })
    except Exception as e:
        return jsonify({
            'errMsg': str(e),
            'status': False
        })
