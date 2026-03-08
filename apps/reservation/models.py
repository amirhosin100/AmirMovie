from django.db import models
from utils.code import random_string

from base.base_model import BaseModel


class Reservation(BaseModel):
    class ReservationStatus(models.TextChoices):
        PENDING = "Pending"
        WATCHED = "Watched"
        CANCELED = "Canceled"
        NOT_WATCHED = "Not Watched"

    user = models.ForeignKey(
        'user.User',
        on_delete=models.CASCADE,
        related_name='reservations',
    )
    show_time = models.ForeignKey(
        'show_time.ShowTime',
        on_delete=models.SET_NULL,
        related_name='reservations',
        null=True,
        blank=True,
    )
    seat_number = models.PositiveSmallIntegerField()

    status = models.CharField(
        max_length=15,
        choices=ReservationStatus.choices,
        default=ReservationStatus.PENDING,
    )

    pdf_file = models.FileField(
        upload_to='reservations/pdf_files/',
        null=True,
        blank=True,
    )

    price = models.PositiveIntegerField(
        default=0,
    )

    is_vip = models.BooleanField(
        default=False,
    )

    code = models.CharField(
        max_length=8,
        unique=True,
        default=random_string
    )

    description = models.JSONField(
        blank=True,
        default=dict
    )

    class Meta:
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user']),
            models.Index(fields=['show_time']),
        ]

    def __str__(self):
        return f"{self.user} - {self.show_time}"

    def save(self, *args, **kwargs):
        if not self.description:
            self.description['show_time'] = {}
            self.description['show_time']['movie'] = self.show_time.movie.title
            self.description['show_time']['cinema'] = self.show_time.cinema.title

        if not self.price:
            self.is_vip, self.price = self.show_time.get_price(self.seat_number)

        super().save(*args, **kwargs)
