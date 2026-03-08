from django.apps import AppConfig


class ReservationConfig(AppConfig):
    name = 'apps.reservation'

    def ready(self):
        import apps.reservation.signals
