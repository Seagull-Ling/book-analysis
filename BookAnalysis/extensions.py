from redis import Redis
import os

redis_host = os.getenv('REDIS_HOST', 'localhost')
redis_port = int(os.getenv('REDIS_PORT', 6379))

try:
    redis_client = Redis(host=redis_host, port=redis_port, decode_responses=False)
    redis_client.ping()
except Exception:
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
