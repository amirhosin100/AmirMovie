from apps.reservation.models import Reservation
from base.base_test import TestBaseReservation


class TestModels(TestBaseReservation):
    def setUp(self):
        super().setUp()

        self.test_reservation = Reservation.objects.create(
            user=self.normal_user,
            show_time=self.show_time,
            seat_number=50,
        )

    def test_save_method(self):
        assert self.test_reservation.is_vip == False
        assert self.test_reservation.price == self.show_time.normal_seat_price

        assert self.reservation.is_vip == True
        assert self.reservation.price == self.show_time.vip_seat_price

        assert self.reservation.description['show_time']['movie'] == self.reservation.show_time.movie.title
        assert self.reservation.description['show_time']['cinema'] == self.reservation.show_time.cinema.title

    def test_signals(self):
        assert self.show_time.description["seats"][str(self.test_reservation.seat_number)]['reserved']
        assert self.show_time.description["seats"][str(self.reservation.seat_number)]['reserved']

        self.test_reservation.status = Reservation.ReservationStatus.CANCELED
        self.test_reservation.save()
        assert not self.show_time.description["seats"][str(self.test_reservation.seat_number)]['reserved']