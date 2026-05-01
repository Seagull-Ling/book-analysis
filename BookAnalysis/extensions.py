import os

class MockRedis:
    def get(self, key):
        return None
    
    def set(self, key, value):
        pass
    
    def setex(self, key, ex, value):
        pass

try:
    from redis import Redis
    redis_host = os.environ.get('REDIS_HOST', 'redis')
    redis_port = int(os.environ.get('REDIS_PORT', 6379))
    redis_client = Redis(host=redis_host, port=redis_port, socket_connect_timeout=2)
    redis_client.ping()
except Exception:
    redis_client = MockRedis()
