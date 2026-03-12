from base.base_test import TestBaseShowTime
from apps.show_time.models import ShowTime


class TestShowTimeModel(TestBaseShowTime):
    def test_reserve_seat_and_unreserved_seat_methods(self):
        num_of_seats = self.show_time.number_of_normal_seats + self.show_time.number_of_vip_seats
        with self.assertRaises(KeyError):
            self.show_time.reserve_seat(num_of_seats + 1)

        assert self.show_time.reserve_seat("10")
        assert not self.show_time.reserve_seat("10")
        assert self.show_time.description["seats"]["10"]["reserved"] == True

        assert self.show_time.unreserved_seat("10")
        assert self.show_time.description["seats"]["10"]["reserved"] == False
        assert self.show_time.reserve_seat("10")

    def test_get_price_method(self):
        vip_seat = '1'
        normal_seat = '50'

        is_vip, price = self.show_time.get_price(vip_seat)
        assert is_vip
        assert price == self.show_time.vip_seat_price

        is_vip, price = self.show_time.get_price(normal_seat)
        assert not is_vip
        assert price == self.show_time.normal_seat_price

    def test_save_method(self):
        show_time = ShowTime.objects.create(
            cinema=self.cinema,
            movie=self.first_movie_with_genre,
            number_of_normal_seats=30,
            number_of_vip_seats=10,
            vip_seat_price=100,
            normal_seat_price=50,
        )
        num_of_seats = show_time.number_of_vip_seats + show_time.number_of_normal_seats

        assert "seats" in show_time.description
        assert len(show_time.description["seats"]) == num_of_seats

        for i in range(num_of_seats):
            assert show_time.description["seats"][str(i + 1)]["reserved"] == False
            if i < 10:
                assert show_time.description["seats"][str(i + 1)]["is_vip"]
            else:
                assert not show_time.description["seats"][str(i + 1)]["is_vip"]


        show_time.description["seats"]["10"]["reserved"] = True
        show_time.save()
        assert show_time.description["seats"]["10"]["reserved"]
