from django.urls import reverse
from rest_framework import status

from base.base_test import TestBase
from apps.user.models import User


class TestUserView(TestBase):
    @classmethod
    def setUpTestData(cls):
        cls.register_url = reverse("normal_user:register")
        cls.info_url = reverse("normal_user:info")

        cls.data = {
            "username": "test_user",
            "password_1": "password",
            "password_2": "password",
        }

    #UserRegisterationView
    def test_user_register_view_with_anonymous_user(self):
        response = self.client.post(
            self.register_url,
            self.data,
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert "access" in response.data
        assert "refresh" in response.data
        assert User.objects.count() == 3
        assert User.objects.filter(username="test_user").exists()

    def test_user_register_view_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.register_url,
            self.data,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_user_register_view_with_invalid_data(self):
        invalid_data = {
            "username": "test_user",
            "password": "",
            "password_1": "invalid_password",
        }
        response = self.client.post(
            self.register_url,
            invalid_data,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    #UserInfoView
    def test_user_info_with_anonymous_user(self):
        response = self.client.get(self.info_url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_info_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.get(self.info_url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["username"] == "normal_user"
