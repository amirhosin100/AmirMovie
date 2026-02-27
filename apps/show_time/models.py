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

    class Meta:
        db_table = 'show_time'
        ordering = ('-date',)
        indexes = (
            models.Index(fields=['-date']),
            models.Index(fields=['expired']),
        )

    def __str__(self):
        return f'{self.cinema} - {self.movie} at {self.date}'