#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import pandas as pd
from .base import BaseModel


class UserBehavior(BaseModel):
    _filename = None
    _columns = ['behavior_id', 'user_id', 'book_url', 'book_name', 'behavior_type', 'timestamp']
    
    def __init__(self, user_id=None):
        self.user_id = user_id
        if user_id:
            self._filename = f'user_behavior_{user_id}.csv'
        super().__init__()
    
    def _get_data_file(self):
        if not self._filename:
            return None
        return os.path.join(
            os.path.abspath(os.path.dirname(os.path.dirname(__file__))),
            'data',
            self._filename
        )
    
    def add_behavior(self, user_id, book_url, book_name, behavior_type):
        from datetime import datetime
        data = {
            'user_id': user_id,
            'book_url': book_url,
            'book_name': book_name,
            'behavior_type': behavior_type,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        return self.create(data)
    
    def get_user_behavior(self, user_id, limit=None):
        behaviors = self.query({'user_id': user_id})
        behaviors.sort(key=lambda x: x['timestamp'], reverse=True)
        if limit:
            return behaviors[:limit]
        return behaviors
    
    def get_clicked_books(self, user_id):
        df = self._read_df()
        clicked = df[(df['user_id'] == user_id) & (df['behavior_type'] == 'click')]
        return clicked['book_url'].unique().tolist()
    
    def get_browsed_books(self, user_id):
        df = self._read_df()
        browsed = df[(df['user_id'] == user_id) & (df['behavior_type'] == 'browse')]
        return browsed['book_url'].unique().tolist()
    
    @staticmethod
    def get_all_users_behavior():
        data_dir = os.path.join(
            os.path.abspath(os.path.dirname(os.path.dirname(__file__))),
            'data'
        )
        all_behaviors = []
        for filename in os.listdir(data_dir):
            if filename.startswith('user_behavior_') and filename.endswith('.csv'):
                filepath = os.path.join(data_dir, filename)
                df = pd.read_csv(filepath)
                all_behaviors.append(df)
        if all_behaviors:
            return pd.concat(all_behaviors, ignore_index=True)
        return pd.DataFrame()
