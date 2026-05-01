#!/usr/bin/python3
# -*- coding: utf-8 -*-
from datetime import datetime
from .base import BaseModel


class Follow(BaseModel):
    _filename = 'follows.csv'
    _columns = ['follow_id', 'follower_id', 'following_id', 'follow_type', 'created_at']
    
    TYPE_USER = 'user'
    TYPE_AUTHOR = 'author'
    
    def __init__(self):
        super().__init__()
    
    def follow_user(self, follower_id, following_id):
        existing = self.query({
            'follower_id': follower_id,
            'following_id': following_id,
            'follow_type': self.TYPE_USER
        })
        if existing:
            return False
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data = {
            'follower_id': follower_id,
            'following_id': following_id,
            'follow_type': self.TYPE_USER,
            'created_at': now
        }
        return self.create(data)
    
    def follow_author(self, follower_id, author_name):
        existing = self.query({
            'follower_id': follower_id,
            'following_id': author_name,
            'follow_type': self.TYPE_AUTHOR
        })
        if existing:
            return False
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data = {
            'follower_id': follower_id,
            'following_id': author_name,
            'follow_type': self.TYPE_AUTHOR,
            'created_at': now
        }
        return self.create(data)
    
    def unfollow(self, follower_id, following_id, follow_type):
        df = self._read_df()
        mask = (
            (df['follower_id'] == follower_id) &
            (df['following_id'] == following_id) &
            (df['follow_type'] == follow_type)
        )
        if mask.any():
            df = df[~mask]
            self._write_df(df)
            return True
        return False
    
    def get_followings(self, follower_id, follow_type=None):
        conditions = {'follower_id': follower_id}
        if follow_type:
            conditions['follow_type'] = follow_type
        return self.query(conditions)
    
    def get_followers(self, following_id, follow_type=None):
        conditions = {'following_id': following_id}
        if follow_type:
            conditions['follow_type'] = follow_type
        return self.query(conditions)
    
    def is_following(self, follower_id, following_id, follow_type):
        existing = self.query({
            'follower_id': follower_id,
            'following_id': following_id,
            'follow_type': follow_type
        })
        return len(existing) > 0
