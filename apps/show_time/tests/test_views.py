from datetime import datetime
from uuid import uuid4
from django.urls import reverse
from rest_framework import status
from rest_framework.permissions import IsAdminUser

from base.base_test import TestBaseShowTime
from apps.show_time.models import ShowTime
from apps.show_time.views import (
    ShowTimeDetailView
)
from apps.show_time.serializers import (
    ShowTimeDetailSerializer
)


class TestView(TestBaseShowTime):
    def setUp(self):
        super().setUp()
        self.create_url = reverse("show_time:create")

        self.data = {
            "cinema_id": self.cinema.id,
            "movie_id": self.first_movie_with_genre.id,
            "date": datetime.now(),
            "number_of_normal_seats": 100,
            "number_of_vip_seats": 10,
            "normal_seat_price": 100000,
            "vip_seat_price": 200000,
        }

    def test_detail_is_set_attributes(self):
        assert ShowTimeDetailView.permission_classes == (IsAdminUser,)
        assert ShowTimeDetailView.serializer_class == ShowTimeDetailSerializer

    # test create view
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.create_url,
            data=self.data,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_normal_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.create_url,
            data=self.data,
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.create_url,
            data=self.data,
        )
        number_of_all_seats = self.data["number_of_normal_seats"] + self.data["number_of_vip_seats"]
        assert response.status_code == status.HTTP_201_CREATED
        assert ShowTime.objects.count() == 2
        assert len(response.data["description"]["seats"]) == number_of_all_seats
        assert response.data["empty_seats"] == number_of_all_seats

        self.data.pop("cinema_id")
        self.data.pop("movie_id")
        self.data.pop("date")
        for key, value in self.data.items():
            assert response.data[key] == value

    def test_invalid_movie_id_or_cinema_id(self):

        for key, value in {"movie_id": "Movie", "cinema_id": "Cinema"}.items():
            main_value = self.data[key]
            self.data[key] = uuid4()

            self.client.force_authenticate(self.super_user)
            response = self.client.post(
                self.create_url,
                data=self.data,
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND
            assert value in response.data["detail"]

            self.data[key] = main_value
