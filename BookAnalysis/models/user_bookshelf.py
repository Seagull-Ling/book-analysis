#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import pandas as pd
from datetime import datetime
from .base import BaseModel


class UserBookshelf(BaseModel):
    _filename = None
    _columns = ['bookshelf_id', 'user_id', 'book_url', 'book_name', 'status', 'progress', 'total_pages', 'added_at', 'updated_at']
    
    STATUS_WANT_TO_READ = 'want_to_read'
    STATUS_READING = 'reading'
    STATUS_COMPLETED = 'completed'
    
    def __init__(self, user_id=None):
        self.user_id = user_id
        if user_id:
            self._filename = f'user_bookshelf_{user_id}.csv'
        super().__init__()
    
    def _get_data_file(self):
        if not self._filename:
            return None
        return os.path.join(
            os.path.abspath(os.path.dirname(os.path.dirname(__file__))),
            'data',
            self._filename
        )
    
    def add_book(self, user_id, book_url, book_name, status=STATUS_WANT_TO_READ, total_pages=0):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data = {
            'user_id': user_id,
            'book_url': book_url,
            'book_name': book_name,
            'status': status,
            'progress': 0,
            'total_pages': total_pages,
            'added_at': now,
            'updated_at': now
        }
        return self.create(data)
    
    def update_progress(self, bookshelf_id, progress):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        return self.update(bookshelf_id, {'progress': progress, 'updated_at': now}, 'bookshelf_id')
    
    def update_status(self, bookshelf_id, status):
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        return self.update(bookshelf_id, {'status': status, 'updated_at': now}, 'bookshelf_id')
    
    def get_by_status(self, user_id, status):
        df = self._read_df()
        result = df[(df['user_id'] == user_id) & (df['status'] == status)]
        return result.to_dict('records')
    
    def get_user_bookshelf(self, user_id):
        df = self._read_df()
        result = df[df['user_id'] == user_id]
        return result.to_dict('records')
    
    def get_book_in_shelf(self, user_id, book_url):
        df = self._read_df()
        result = df[(df['user_id'] == user_id) & (df['book_url'] == book_url)]
        if len(result) > 0:
            return result.iloc[0].to_dict()
        return None
    
    def get_reading_progress(self, user_id):
        df = self._read_df()
        reading = df[(df['user_id'] == user_id) & (df['status'] == self.STATUS_READING)]
        progress_list = []
        for _, row in reading.iterrows():
            progress_percent = 0
            if row['total_pages'] > 0:
                progress_percent = round((row['progress'] / row['total_pages']) * 100, 1)
            progress_list.append({
                'book_name': row['book_name'],
                'book_url': row['book_url'],
                'progress': int(row['progress']),
                'total_pages': int(row['total_pages']),
                'progress_percent': progress_percent
            })
        return progress_list
