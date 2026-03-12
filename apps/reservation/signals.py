from django.db.models.signals import pre_delete, post_save
from django.dispatch import receiver
import logging

from apps.reservation.models import Reservation

logger = logging.getLogger(__name__)


@receiver(pre_delete, sender=Reservation)
def reservation_delete(sender, instance, **kwargs):
    instance.show_time.unreserved_seat(str(instance.seat_number))


@receiver(post_save, sender=Reservation)
def reservation_save(sender, instance, created, **kwargs):
    if created:
        reserved = instance.show_time.reserve_seat(str(instance.seat_number))
        if not reserved:
            logger.warning("reservation already reserved! "
                           "reservation id is %s,seat_number is %s" %
                           (instance.id, instance.seat_number))

    if instance.status == Reservation.ReservationStatus.CANCELED:
        instance.show_time.unreserved_seat(str(instance.seat_number))
