from rest_framework import serializers

from apps.reservation.models import Reservation


class ReservationAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = (
            'id',
            'user',
            'show_time',
            'seat_number',
            'status',
            'code',
            'pdf_file',
            'description',
            'created_at',
            'updated_at',
        )