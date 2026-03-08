from rest_framework import serializers

from apps.reservation.models import Reservation


class ReservationAdminDetailSerializer(serializers.ModelSerializer):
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
            'price',
            'is_vip',
            'created_at',
            'updated_at',
        )
        #read only all of fields
        read_only_fields = fields