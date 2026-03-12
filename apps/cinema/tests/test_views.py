from django.urls import reverse
from rest_framework import status
from django.test import SimpleTestCase

from apps.cinema.models import Cinema
from base.base_test import TestBaseCinema
from apps.cinema.views import (
    CinemaDetailUpdateDestroyView,
    CinemaDetailSerializer
)
from core.permissions.common_permissions import IsAdminOrReadOnly


class TestBase(TestBaseCinema):
    @classmethod
    def setUpTestData(cls):
        cls.create_url = reverse('cinema:create')
        cls.list_url = reverse('cinema:list')
        cls.detail_url = lambda cinema_id: reverse('cinema:retrieve', args=(cinema_id,))
        cls.update_url = lambda cinema_id: reverse('cinema:update', args=(cinema_id,))
        cls.delete_url = lambda cinema_id: reverse('cinema:delete', args=(cinema_id,))

        cls.data = {
            "title": "test title",
            "description": "test description",
        }


class TestCinemaListView(TestBase):
    def test_list(self):
        response = self.client.get(self.list_url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

        assert response.data[0]['title'] == self.cinema_1.title
        assert response.data[1]['title'] == self.cinema_2.title


class TestCinemaCreateView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.create_url,
            self.data,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert Cinema.objects.count() == 2

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.create_url,
            self.data,
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert Cinema.objects.count() == 2

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.create_url,
            self.data,
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert Cinema.objects.count() == 3
        assert response.data['title'] == self.data['title']

    def test_without_data(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.create_url,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert Cinema.objects.count() == 2


class TestCinemaDetailUpdateDestroyView(SimpleTestCase):
    def test_set_attributes(self):
        assert CinemaDetailUpdateDestroyView.permission_classes == (IsAdminOrReadOnly,)
        assert CinemaDetailUpdateDestroyView.lookup_url_kwarg == 'cinema_id'
        assert CinemaDetailUpdateDestroyView.serializer_class == CinemaDetailSerializer
