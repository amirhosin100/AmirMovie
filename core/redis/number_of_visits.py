from core.redis.connection import RedisConnection
from datetime import datetime, timedelta
import re


class Visit:
    def __init__(self, prefix):
        self._redis = RedisConnection().get_redis_client()
        self.date_regex = "[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]"
        self.regex = rf"{self.date_regex}_{self.date_regex}"

        self._previous_key = None
        self._main_key = None
        self.today_key = datetime.now().strftime("%m-%d")
        self.prefix = prefix

        self._set_main_key()

    def add_visit(self):
        number = self._redis.hget(self._main_key, self.today_key)
        if number:
            number = int(number)
            self._redis.hset(self._main_key, self.today_key, number + 1)
        else:
            self._redis.hset(self._main_key, self.today_key, 1)

        return True

    @property
    def visits(self):
        visits = self._get_all_visits(self._main_key)
        return visits

    @property
    def visits_in_previous_month(self):
        if self._previous_key:
            visits = self._get_all_visits(self._previous_key)
            return visits
        return False

    @property
    def number_of_visits(self):
        visits = self.visits
        return self.count_visits(visits)

    @property
    def number_of_visits_in_previous_month(self):
        visits = self.visits_in_previous_month
        if visits:
            return self.count_visits(visits)
        return False

    def _set_main_key(self):

        def set_main_and_previous_key():
            self._main_key = self._get_latest_key(keys)
            keys.remove(self._main_key)
            self._previous_key = self._get_latest_key(keys)
            keys.remove(self._previous_key)

        # check if keys exists
        keys = self._redis.keys(f"{self.prefix}:{self.regex}")
        if keys:
            keys = self._decode_keys(keys)
            if len(keys) == 1:
                self._main_key = keys[0]

            elif len(keys) == 2:
                set_main_and_previous_key()

            else:
                set_main_and_previous_key()
                self._redis.delete(*keys)

        else:
            self._main_key = self._create_new_key()

        # check expire key
        if self._check_expired_key(self._main_key):
            self._create_new_key()
            self._set_main_key()

    def _get_latest_key(self, keys):
        keys = self._decode_keys(keys)

        start_date_latest_key = datetime.strptime(re.findall(self.date_regex, keys[0])[0], "%Y-%m-%d")
        latest_key = keys[0]
        for key in keys:
            start_date_key = datetime.strptime(re.findall(self.date_regex, key)[0], "%Y-%m-%d")
            if start_date_key > start_date_latest_key:
                start_date_latest_key = start_date_key
                latest_key = key

        return latest_key

    def _check_expired_key(self, key):
        end_date = datetime.strptime(re.findall(self.date_regex, key)[1], "%Y-%m-%d")
        if datetime.now() > end_date:
            return True
        return False

    def _create_new_key(self):
        start_date = datetime.now()
        end_date = start_date + timedelta(days=30)

        start_date_formatted = start_date.strftime("%Y-%m-%d")
        end_date_formatted = end_date.strftime("%Y-%m-%d")

        key = f"{self.prefix}:{start_date_formatted}_{end_date_formatted}"
        self._redis.hset(key, self.today_key, 0)

        return key

    def _get_all_visits(self, key):
        visits = self._redis.hgetall(key)
        visits = {key.decode('utf-8'): int(value.decode('utf-8')) for key, value in visits.items()}

        return visits

    def delete_all_keys(self):
        keys = self._redis.keys(f"{self.prefix}:{self.regex}")
        self._redis.delete(*keys)

        return True

    def order_key(self, key: str):
        if key == "main":
            key = self._main_key
        elif key == "old":
            key = self._previous_key
        else:
            raise ValueError("key must be 'main' or 'old'")

        if key:
            start_date, end_date = self.get_start_and_end_date(key)
            while start_date <= end_date:
                date_formatted = start_date.strftime("%m-%d")
                if not self._redis.hget(key, date_formatted):
                    self._redis.hset(key, date_formatted, 0)

                start_date += timedelta(days=1)

    @staticmethod
    def _decode_keys(keys):
        if not keys:
            raise ValueError("Keys must not be empty")

        return [key.decode('utf-8') if type(key) == bytes else key for key in keys]

    @staticmethod
    def count_visits(visits: dict):
        number = 0
        for value in visits.values():
            number += value

        return number

    @staticmethod
    def get_start_and_end_date(key):
        times = key.split(':')[1]
        times = times.split('_')
        times = [datetime.strptime(time, "%Y-%m-%d") for time in times]
        start_time, end_time = times

        return start_time, end_time
