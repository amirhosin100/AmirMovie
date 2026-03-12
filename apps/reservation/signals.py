from django.db.models.signals import pre_delete, post_save
from django.dispatch import receiver

from apps.reservation.models import Reservation


@receiver(pre_delete, sender=Reservation)
def reservation_delete(sender, instance, **kwargs):
    instance.show_time.unreserved_seat(instance.seat_number)


@receiver(post_save, sender=Reservation)
def reservation_save(sender, instance, created, **kwargs):
    if created:
        try:
            instance.show_time.reserve_seat(instance.seat_number)
        finally:
            pass

    if instance.status == Reservation.ReservationStatus.CANCELED:
        instance.show_time.unreserved_seat(instance.seat_number)
