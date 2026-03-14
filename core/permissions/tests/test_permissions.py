from django.contrib.auth.models import AnonymousUser
from rest_framework.test import APIRequestFactory
from django.urls import reverse
from base.base_test import TestBase

from core.permissions.common_permissions import IsAdminOrReadOnly


class TestIsAdminOrReadOnly(TestBase):
    def setUp(self):
        super().setUp()
        self.factory = APIRequestFactory()
        self.example_url = reverse("user_reservation:list")
        self.permission = IsAdminOrReadOnly()

        self.get_request = self.factory.get(self.example_url)
        self.post_request = self.factory.post(self.example_url)
        self.put_request = self.factory.put(self.example_url)
        self.patch_request = self.factory.patch(self.example_url)
        self.delete_request = self.factory.delete(self.example_url)

        self.safe_requests = [
            self.get_request,
        ]
        self.unsafe_requests = [
            self.post_request,
            self.put_request,
            self.patch_request,
            self.delete_request
        ]

    def test_by_admin_user(self):
        for request in self.safe_requests + self.unsafe_requests:
            request.user = self.super_user
            assert self.permission.has_permission(request, view=None)

    def test_by_authenticated_user(self):
        for request in self.safe_requests:
            request.user = self.normal_user
            assert self.permission.has_permission(request, view=None)

        for request in self.unsafe_requests:
            request.user = self.normal_user
            assert not self.permission.has_permission(request, view=None)

    def test_by_anonymous_user(self):
        for request in self.safe_requests:
            request.user = AnonymousUser()
            assert self.permission.has_permission(request, view=None)

        for request in self.unsafe_requests:
            request.user = AnonymousUser()
            assert not self.permission.has_permission(request, view=None)


