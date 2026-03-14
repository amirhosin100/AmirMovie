from core.redis.number_of_visits import Visit
from unittest import TestCase, mock
import datetime


class TestVisit(TestCase):
    example_prefix = 'test_visit'

    @classmethod
    def setUpClass(cls):
        cls.now = datetime.datetime.now()
        cls.yesterday = cls.now - datetime.timedelta(days=1)
        cls.after_one_month = cls.now + datetime.timedelta(days=30)

        cls.str_now = cls.now.strftime("%Y-%m-%d")
        cls.str_yesterday = cls.yesterday.strftime("%Y-%m-%d")
        cls.str_after_one_month = cls.after_one_month.strftime("%Y-%m-%d")

        cls.md_now = cls.now.strftime("%m-%d")
        cls.md_yesterday = cls.yesterday.strftime("%m-%d")
        cls.md_after_one_month = cls.after_one_month.strftime("%m-%d")

    def setUp(self):
        self.visit = Visit(self.example_prefix)

    def tearDown(self):
        self.visit.delete_all_keys()

    def make_keys(self, number, days=30):
        for i in range(number):
            start_time = self.now - datetime.timedelta(days=days)
            str_start_time = start_time.strftime("%Y-%m-%d")
            end_time = start_time + datetime.timedelta(days=29)
            main_key_mock = f"{self.example_prefix}:{str_start_time}_{end_time.strftime('%Y-%m-%d')}"
            self.visit._redis.hset(main_key_mock, end_time.strftime("%m-%d"), 10)
            days += 30
            yield main_key_mock

    def test_without_key_in_redis(self):
        self.assertEqual(f"{self.example_prefix}:{self.str_now}_{self.str_after_one_month}",
                         self.visit._main_key)
        self.assertEqual(0, self.visit.visits[self.md_now])
        for i in range(5):
            self.visit.add_visit()
            self.assertEqual(i + 1, self.visit.visits[self.md_now])

    def test_with_one_key_before(self):
        after_one_month = (self.yesterday + datetime.timedelta(days=30)).strftime("%Y-%m-%d")
        main_key_mock = f"{self.example_prefix}:{self.str_yesterday}_{after_one_month}"

        self.visit.delete_all_keys()
        self.visit._redis.hset(main_key_mock, self.md_yesterday, 10)
        self.visit._set_main_key()
        self.assertEqual(self.visit.visits[self.md_yesterday], 10)

        self.visit.add_visit()
        self.assertEqual(self.visit.visits[self.md_now], 1)
        self.assertEqual(self.visit.visits[self.md_yesterday], 10)
        self.assertEqual(self.visit.number_of_visits, 11)

    def test_with_one_expired_key(self):
        start_time = (self.now - datetime.timedelta(days=30)).strftime("%Y-%m-%d")
        end_time = self.str_yesterday
        main_key_mock = f"{self.example_prefix}:{start_time}_{end_time}"

        self.visit.delete_all_keys()
        self.visit._redis.hset(main_key_mock, self.md_yesterday, 10)
        self.assertIsNone(self.visit._previous_key)

        # changed keys
        self.visit._set_main_key()
        self.assertEqual(self.visit.visits_in_previous_month[self.md_yesterday], 10)
        self.assertEqual(self.visit.visits[self.md_now], 0)
        self.assertIsNotNone(self.visit._previous_key)
        self.assertEqual(
            f"{self.example_prefix}:{(self.now - datetime.timedelta(days=30)).strftime("%Y-%m-%d")}_{self.str_yesterday}",
            self.visit._previous_key
        )
        self.assertEqual(f"{self.example_prefix}:{self.str_now}_{self.str_after_one_month}",
                         self.visit._main_key)

        self.visit.add_visit()
        self.assertEqual(self.visit.visits[self.md_now], 1)
        self.assertEqual(self.visit.number_of_visits, 1)
        self.assertEqual(self.visit.visits_in_previous_month[self.md_yesterday], 10)
        self.assertEqual(self.visit.number_of_visits_in_previous_month, 10)

    def test_with_two_expired_keys(self):
        self.visit.delete_all_keys()
        keys = list(self.make_keys(2, 30))

        self.assertIsNone(self.visit._previous_key)
        self.visit._set_main_key()
        self.assertIsNotNone(self.visit._previous_key)
        self.assertEqual(f"{self.example_prefix}:{self.str_now}_{self.str_after_one_month}",
                         self.visit._main_key)
        self.assertEqual(
            f"{self.example_prefix}:{(self.now - datetime.timedelta(days=30)).strftime("%Y-%m-%d")}_{self.str_yesterday}",
            self.visit._previous_key
        )

    def test_with_two_keys(self):
        self.visit.delete_all_keys()
        keys = list(self.make_keys(2, 0))
        new_key = keys[0]
        old_key = keys[1]

        self.assertIsNone(self.visit._previous_key)
        self.visit._set_main_key()
        self.assertEqual(self.visit._main_key, new_key)
        self.assertEqual(self.visit._previous_key, old_key)
        self.assertEqual(self.visit.number_of_visits, 10)
        self.assertEqual(self.visit.number_of_visits_in_previous_month, 10)

    def test_count_visits(self):
        visits = {
            "01-03": 10,
            "01-04": 20,
            "01-05": 30,
        }
        num = self.visit.count_visits(visits)
        self.assertEqual(num, 60)

    def test_order_method(self):
        keys = self.visit._redis.hgetall(self.visit._main_key)
        self.assertEqual(len(keys), 1)

        self.visit.add_visit()
        self.visit.order_key("main")

        # test isn't changed data
        start_date, end_date = self.visit.get_start_and_end_date(self.visit._main_key)
        date_formatted = start_date.strftime("%m-%d")
        value = int(self.visit._redis.hget(self.visit._main_key, date_formatted).decode("utf-8"))
        self.assertEqual(value, 1)

        # test exist all keys
        while start_date <= end_date:
            date_formatted = start_date.strftime("%m-%d")
            self.assertTrue(self.visit._redis.hexists(self.visit._main_key, date_formatted))
            start_date += datetime.timedelta(days=1)
