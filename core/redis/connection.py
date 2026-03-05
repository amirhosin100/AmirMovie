from redis import Redis
from django.conf import settings


class RedisConnection:
    def __init__(self):
        try:
            redis_location = settings.REDIS_DATABASE['default']['LOCATION']
            redis_port = settings.REDIS_DATABASE['default']['PORT']
            redis_db = settings.REDIS_DATABASE['default']['DB']

            self.redis = Redis(redis_location,redis_port,redis_db,encoding='utf-8')
        except:
            raise ValueError("REDIS_DATABASE configuration didn't set")

    def get_redis_client(self):
        return self.redis

    def __del__(self):
        self.redis.close()
