from unittest import case

from django.db import models
from django.utils import timezone

from base.base_model import BaseModel


class ShowTime(BaseModel):
    cinema = models.ForeignKey(
        'cinema.Cinema',
        on_delete=models.PROTECT,
        related_name='show_times',
    )

    movie = models.ForeignKey(
        'movie.Movie',
        on_delete=models.PROTECT,
        related_name='show_times',
    )

    date = models.DateTimeField(
        default=timezone.now,
    )

    empty_seats = models.PositiveSmallIntegerField()

    expired = models.BooleanField(
        default=False
    )

    description = models.JSONField(
        default=dict
    )
    normal_seat_price = models.PositiveIntegerField()
    vip_seat_price = models.PositiveIntegerField()

    number_of_normal_seats = models.PositiveSmallIntegerField()
    number_of_vip_seats = models.PositiveSmallIntegerField()

    class Meta:
        db_table = 'show_time'
        ordering = ('-date',)
        indexes = (
            models.Index(fields=['-date']),
            models.Index(fields=['expired']),
        )

    def __str__(self):
        return f'{self.cinema} - {self.movie} at {self.date}'

    def _check_reserve_seat(self, seat_number: str):
        """
        Check exist seat.
        And if seat is reserved, returns True else False
        :param seat_number:
        :return:
        """
        try:
            seat = self.description['seats'][seat_number]
        except KeyError:
            raise KeyError("seat with number %s does not exist" % seat_number)

        if seat['reserved']:
            return True
        return False

    def reserve_seat(self, seat_number: str):
        seat_number = str(seat_number)
        # if seat was not reserved
        if not self._check_reserve_seat(seat_number):
            self.description['seats'][seat_number]['reserved'] = True
            self.save()
            return True
        return False

    def unreserved_seat(self, seat_number):
        seat_number = str(seat_number)
        # check seat exists
        self._check_reserve_seat(seat_number)

        self.description['seats'][seat_number]['reserved'] = False
        self.save()

        return True

    def get_price(self, seat_number):
        seat_number = str(seat_number)
        # check seat exists
        self._check_reserve_seat(seat_number)
        if self.description['seats'][seat_number]['is_vip']:
            return True, self.vip_seat_price
        return False, self.normal_seat_price

    def save(self, *args, **kwargs):
        # fill description field when object is created
        if not self.description:
            self.empty_seats = self.number_of_normal_seats + self.number_of_vip_seats

            self.description['seats'] = {}
            vs = self.number_of_vip_seats

            for number in range(vs):
                self.description['seats'][str(number + 1)] = {
                    "is_vip": True,
                    "reserved": False,
                }

            for number in range(vs, self.empty_seats):
                self.description['seats'][str(number + 1)] = {
                    "is_vip": False,
                    "reserved": False,
                }

        super().save(*args, **kwargs)
