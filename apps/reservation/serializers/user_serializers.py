from rest_framework import serializers

from apps.reservation.models import Reservation


class ReservationUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = (
            'id',
            'show_time',
            'seat_number',
            'status',
            'code',
        )
        read_only_fields = (
            'id',
            'status',
            'code',
            'show_time'
        )
