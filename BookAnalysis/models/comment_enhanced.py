#!/usr/bin/python3
# -*- coding: utf-8 -*-
from datetime import datetime
from .base import BaseModel


class CommentEnhanced(BaseModel):
    _filename = 'comments_enhanced.csv'
    _columns = ['comment_id', 'user_id', 'book_url', 'content', 'parent_comment_id', 'created_at', 'likes_count']
    
    def __init__(self):
        super().__init__()
    
    def add_comment(self, user_id, book_url, content, parent_comment_id=None):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data = {
            'user_id': user_id,
            'book_url': book_url,
            'content': content,
            'parent_comment_id': parent_comment_id if parent_comment_id else 0,
            'created_at': now,
            'likes_count': 0
        }
        return self.create(data)
    
    def get_book_comments(self, book_url):
        df = self._read_df()
        comments = df[df['book_url'] == book_url]
        comments = comments.sort_values('created_at', ascending=False)
        return comments.to_dict('records')
    
    def get_replies(self, comment_id):
        df = self._read_df()
        replies = df[df['parent_comment_id'] == comment_id]
        replies = replies.sort_values('created_at', ascending=True)
        return replies.to_dict('records')
    
    def increment_likes(self, comment_id):
        comment = self.get_by_id(comment_id, 'comment_id')
        if comment:
            new_likes = comment['likes_count'] + 1
            return self.update(comment_id, {'likes_count': new_likes}, 'comment_id')
        return False


class CommentLike(BaseModel):
    _filename = 'comment_likes.csv'
    _columns = ['like_id', 'user_id', 'comment_id', 'created_at']
    
    def __init__(self):
        super().__init__()
    
    def add_like(self, user_id, comment_id):
        existing = self.query({'user_id': user_id, 'comment_id': comment_id})
        if existing:
            return False
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data = {
            'user_id': user_id,
            'comment_id': comment_id,
            'created_at': now
        }
        return self.create(data)
    
    def has_liked(self, user_id, comment_id):
        existing = self.query({'user_id': user_id, 'comment_id': comment_id})
        return len(existing) > 0
