from django.test import SimpleTestCase
from uuid import uuid4
from apps.show_time.serializers import (
    ShowTimeCreateSerializer
)


class TestShowTimeCreateSerializer(SimpleTestCase):
    def setUp(self):
        self.data = {
            "cinema_id": uuid4(),
            "movie_id": uuid4(),
            "number_of_normal_seats": 100,
            "number_of_vip_seats": 10,
            "normal_seat_price": 100000,
            "vip_seat_price": 200000,
        }

    def test_invalid_number_of_normal_seats(self):
        for invalid_num in (19, 0, 201):
            self.data["number_of_normal_seats"] = invalid_num
            serializer = ShowTimeCreateSerializer(data=self.data)
            assert not serializer.is_valid()

    def test_invalid_number_of_vip_seats(self):
        self.data["number_of_vip_seats"] = 201
        serializer = ShowTimeCreateSerializer(data=self.data)
        assert not serializer.is_valid()

    def test_valid_number_of_normal_seats(self):
        for valid_num in (200, 20, 150):
            self.data["number_of_normal_seats"] = valid_num
            serializer = ShowTimeCreateSerializer(data=self.data)
            assert serializer.is_valid()

    def test_valid_number_of_vip_seats(self):
        for valid_num in (0, 20, 200):
            self.data["number_of_vip_seats"] = valid_num
            serializer = ShowTimeCreateSerializer(data=self.data)
            assert serializer.is_valid()
