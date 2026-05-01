#!/usr/bin/python3
# -*- coding: utf-8 -*-
import pandas as pd
from .base import BaseModel, convert_numpy_types


class User(BaseModel):
    _filename = 'users.csv'
    _columns = ['user_id', 'username', 'password', 'role', 'email', 'created_at', 'last_login']
    
    def __init__(self):
        super().__init__()
    
    def get_by_username(self, username):
        df = self._read_df()
        result = df[df['username'] == username]
        if len(result) > 0:
            return convert_numpy_types(result.iloc[0].to_dict())
        return None
    
    def authenticate(self, username, password):
        user = self.get_by_username(username)
        if user and str(user['password']) == str(password):
            return user
        return None
    
    def get_all_readers(self):
        df = self._read_df()
        readers = df[df['role'] == 'reader']
        return convert_numpy_types(readers.to_dict('records'))
    
    def update_last_login(self, user_id):
        from datetime import datetime
        return self.update(user_id, {'last_login': datetime.now().strftime('%Y-%m-%d %H:%M:%S')}, 'user_id')
