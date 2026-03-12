from django.urls import reverse
from rest_framework import status
from uuid import uuid4

from apps import reservation
from apps.reservation.models import Reservation
from apps.show_time.models import ShowTime
from base.base_test import TestBaseReservation


class TestBase(TestBaseReservation):
    @classmethod
    def setUpTestData(cls):
        cls.user_create_url = lambda show_time_id: reverse("user_reservation:create", args=[show_time_id])
        cls.user_list_url = reverse("user_reservation:list")
        cls.user_detail_url = lambda reservation_id: reverse("user_reservation:retrieve", args=[reservation_id])
        cls.user_cancel_url = lambda reservation_id: reverse("user_reservation:cancel", args=[reservation_id])

        cls.admin_list_url = reverse("admin_reservation:list")
        cls.admin_detail_url = lambda reservation_id: reverse("admin_reservation:retrieve", args=[reservation_id])
        cls.admin_verify_url = lambda code: reverse("admin_reservation:verify", args=[code])
        cls.admin_check_url = lambda reservation_id: reverse("admin_reservation:check", args=[reservation_id])

    def setUp(self):
        super().setUp()
        self.data = {
            "seat_number": 10
        }


class TestReservationUserCreateView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.user_create_url(self.show_time.id),
            self.data,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert Reservation.objects.count() == 2

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.user_create_url(self.show_time.id),
            self.data,
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert Reservation.objects.count() == 3

    def test_with_invalid_data(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.user_create_url(uuid4()),
            self.data,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert Reservation.objects.count() == 2

    def test_with_invalid_seat_number(self):
        self.client.force_authenticate(self.super_user)
        self.data['seat_number'] = 1000
        response = self.client.post(
            self.user_create_url(uuid4()),
            self.data,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert Reservation.objects.count() == 2

    def test_had_reservation(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.user_create_url(self.show_time.id),
            self.data,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["detail"] == "you have a reservation for this show time"

    def test_had_reserved(self):
        self.client.force_authenticate(self.super_user)
        self.data['seat_number'] = 1
        response = self.client.post(
            self.user_create_url(self.show_time.id),
            self.data,
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["detail"] == "seat number 1 is reserved"


class TestReservationUserListView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.get(
            self.user_list_url,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.get(
            self.user_list_url,
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1


class TestReservationUserDetailView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.get(
            self.user_detail_url(self.reservation.id),
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.get(
            self.user_detail_url(self.reservation.id),
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["id"] == str(self.reservation.id)

    def test_with_other_user(self):
        self.client.force_authenticate(self.other_user)
        response = self.client.get(
            self.user_detail_url(self.reservation.id),
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestReservationUserCancelView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.user_cancel_url(self.reservation.id),
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.user_cancel_url(self.reservation.id),
        )
        self.reservation.refresh_from_db()
        self.show_time.refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert self.reservation.status == Reservation.ReservationStatus.CANCELED
        assert not self.show_time.description["seats"][f"{self.reservation.seat_number}"]["reserved"]
        assert response.data["detail"] == "reservation with id %s has been cancelled" % self.reservation.id

    def test_with_other_user(self):
        self.client.force_authenticate(self.other_user)
        response = self.client.post(
            self.user_cancel_url(self.reservation.id),
        )
        self.reservation.refresh_from_db()
        self.show_time.refresh_from_db()
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert self.reservation.status == Reservation.ReservationStatus.PENDING
        assert self.show_time.description["seats"][f"{self.reservation.seat_number}"]["reserved"]
        assert response.data["detail"] == "reservation with id %s does not exist" % self.reservation.id

    def test_with_watched_reservation(self):
        self.reservation.status = Reservation.ReservationStatus.WATCHED
        self.reservation.save()
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.user_cancel_url(self.reservation.id),
        )
        self.reservation.refresh_from_db()
        self.show_time.refresh_from_db()
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert self.show_time.description["seats"][f"{self.reservation.seat_number}"]["reserved"]
        assert response.data["detail"] == "you cannot cancel the reservation"


class TestReservationAdminListView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.get(
            self.admin_list_url,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.get(
            self.admin_list_url,
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_with_admin_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.get(
            self.admin_list_url,
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2


class TestReservationAdminDetailView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.get(
            self.admin_detail_url(self.reservation.id),
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.get(
            self.admin_detail_url(self.reservation.id),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_with_admin_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.get(
            self.admin_detail_url(self.reservation.id),
        )
        assert response.status_code == status.HTTP_200_OK
        assert "pdf_file" in response.data


class TestReservationAdminVerifyView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.admin_verify_url(self.reservation.code),
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.admin_verify_url(self.reservation.code),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_with_admin_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.admin_verify_url(self.reservation.code),
        )
        assert response.status_code == status.HTTP_200_OK
        assert "reservation_id" in response.data

    def test_with_invalid_code(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.admin_verify_url("AAAAAAAA"),
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestReservationAdminCheckView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.admin_check_url(self.reservation.id),
        )
        self.reservation.refresh_from_db()
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert self.reservation.status == Reservation.ReservationStatus.PENDING

    def test_with_authenticated_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.admin_check_url(self.reservation.id),
        )
        self.reservation.refresh_from_db()
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert self.reservation.status == Reservation.ReservationStatus.PENDING

    def test_with_admin_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.admin_check_url(self.reservation.id),
        )
        self.reservation.refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert self.reservation.status == Reservation.ReservationStatus.WATCHED

    def test_with_invalid_id(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.admin_check_url(uuid4()),
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND