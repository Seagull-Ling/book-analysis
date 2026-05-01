#!/usr/bin/python3
# -*- coding: utf-8 -*-
from flask import Blueprint, jsonify, request, session
from functools import wraps

from ..models.user import User
from ..models.user_behavior import UserBehavior
from ..models.user_bookshelf import UserBookshelf
from ..models.comment_enhanced import CommentEnhanced, CommentLike
from ..models.follow import Follow
from ..models.publisher_location import PublisherLocation
from ..recommendation.collaborative_filtering import CollaborativeFiltering
from ..analysis.commentCategories import Analysis as commentCategoriesAnalysis
from ..analysis.dynamicNumberOfPublisher import Analysis as dynamicNumberOfPublisherAnalysis
from ..analysis.everyMonthCommentNum import Analysis as everyMonthCommentNumAnalysis
from ..analysis.everyMonthPublishNum import Analysis as everyMonthPublishNumAnalysis
from ..analysis.proportionOfChineseAndForeignAuthors import Analysis as proportionOfChineseAndForeignAuthorsAnalysis
from ..analysis.top10Authors import Analysis as top10AuthorsAnalysis
from ..analysis.top10BookCategories import Analysis as top10BookCategoriesAnalysis
from ..analysis.top10Publisher import Analysis as top10PublisherAnalysis
from ..analysis.wordCloud import Analysis as wordCloudAnalysis
from ..extensions import redis_client

api = Blueprint('simple_api', __name__, url_prefix='/v1')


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
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'errMsg': '用户名和密码不能为空', 'status': False}), 400
    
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
        return jsonify({'errMsg': '用户名或密码错误', 'status': False}), 401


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
    
    cf = CollaborativeFiltering()
    recommendations = cf.get_user_guess_you_like(user_id, top_n=10)
    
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
    
    cf = CollaborativeFiltering()
    similar_books_list = cf.get_similar_books(book_url, top_n=10)
    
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
        from ..utils.base import Util
        book_df = Util.readCsv('bookInfo.csv')
        location_model = PublisherLocation()
        location_df = location_model._read_df()
        
        province_publishers = location_df[location_df['province'] == province]['publisher'].unique()
        
        province_books = book_df[book_df['publisher'].isin(province_publishers)]
        
        tag_distribution = dict(province_books['tag'].value_counts())
        
        books_list = province_books[['name', 'author', 'publisher', 'tag', 'score', 'url']].to_dict('records')
        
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
        from ..utils.base import Util
        book_df = Util.readCsv('bookInfo.csv')
        
        publisher_books = book_df[book_df['publisher'] == publisher_name]
        
        tag_distribution = dict(publisher_books['tag'].value_counts())
        
        books_list = publisher_books[['name', 'author', 'publisher', 'tag', 'score', 'url']].to_dict('records')
        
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


@api.route('/data/commentCategories', methods=['GET'])
def comment_categories():
    data = redis_client.get('commentCategories')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': commentCategoriesAnalysis().getData()
        }
        try:
            redis_client.set('commentCategories', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/dynamicNumberOfPublisher', methods=['GET'])
def dynamic_number_of_publisher():
    data = redis_client.get('dynamicNumberOfPublisher')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': dynamicNumberOfPublisherAnalysis().getData()
        }
        try:
            redis_client.set('dynamicNumberOfPublisher', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/everyMonthCommentNum', methods=['GET'])
def every_month_comment_num():
    data = redis_client.get('everyMonthCommentNum')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': everyMonthCommentNumAnalysis().getData()
        }
        try:
            redis_client.set('everyMonthCommentNum', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/everyMonthPublishNum', methods=['GET'])
def every_month_publish_num():
    data = redis_client.get('everyMonthPublishNum')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': everyMonthPublishNumAnalysis().getData()
        }
        try:
            redis_client.set('everyMonthPublishNum', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/proportionOfChineseAndForeignAuthors', methods=['GET'])
def proportion_of_chinese_and_foreign_authors():
    data = redis_client.get('proportionOfChineseAndForeignAuthors')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': proportionOfChineseAndForeignAuthorsAnalysis().getData()
        }
        try:
            redis_client.set('proportionOfChineseAndForeignAuthors', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/top10Authors', methods=['GET'])
def top10_authors():
    data = redis_client.get('top10Authors')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': top10AuthorsAnalysis().getData()
        }
        try:
            redis_client.set('top10Authors', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/top10BookCategories', methods=['GET'])
def top10_book_categories():
    data = redis_client.get('top10BookCategories')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': top10BookCategoriesAnalysis().getData()
        }
        try:
            redis_client.set('top10BookCategories', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/top10Publisher', methods=['GET'])
def top10_publisher():
    data = redis_client.get('top10Publisher')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': top10PublisherAnalysis().getData()
        }
        try:
            redis_client.set('top10Publisher', str(data))
        except Exception:
            pass
        return jsonify(data)


@api.route('/data/wordCloud', methods=['GET'])
def word_cloud():
    data = redis_client.get('wordCloud')
    if data:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return jsonify(eval(data))
    else:
        data = {
            'errMsg': '',
            'status': True,
            'data': wordCloudAnalysis().getData()
        }
        try:
            redis_client.set('wordCloud', str(data))
        except Exception:
            pass
        return jsonify(data)
