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

    def reserve_seat(self, seat_number):
        try :
            seat = self.description['seats'][str(seat_number)]
        except KeyError :
            raise KeyError("seat with number %s does not exist" % seat_number)

        if seat['reserved']:
            return False

        self.description['seats'][str(seat_number)]['reserved'] = True
        self.save()
        return True


    def save(self, *args, **kwargs):
        self.empty_seats = self.number_of_normal_seats + self.number_of_vip_seats

        self.description['seats'] = {}
        vs = self.number_of_vip_seats

        for number in range(vs):
            self.description['seats'][number + 1] = {
                "is_vip": True,
                "reserved": False,
            }

        for number in range(vs, self.empty_seats):
            self.description['seats'][number + 1] = {
                "is_vip": False,
                "reserved": False,
            }

        super().save(*args, **kwargs)
