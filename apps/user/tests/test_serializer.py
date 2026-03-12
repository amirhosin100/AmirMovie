from apps.user.serializers.user_serializer import (
    UserRegistrationSerializer
)

from base.base_test import TestBase


class TestUserRegistrationSerializer(TestBase):

    def setUp(self):
        self.data = {
            "username": "test_user",
            "password_1": "1234",
            "password_2": "1234",
        }

    def test_with_valid_data(self):
        serializer = UserRegistrationSerializer(data=self.data)
        assert serializer.is_valid()

    def test_with_invalid_data(self):
        self.data["password_2"] = "invalid_pass"
        serializer = UserRegistrationSerializer(data=self.data)
        assert not serializer.is_valid()
