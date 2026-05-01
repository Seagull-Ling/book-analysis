#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os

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
