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
            'price',
            'is_vip'
        )
        read_only_fields = (
            'id',
            'status',
            'code',
            'show_time',
            'price',
            'is_vip',
        )


class ReservationUserDetailSerializer(ReservationUserSerializer):
    class Meta(ReservationUserSerializer.Meta):
        #read only all fields
        read_only_fields = (
            'id',
            'status',
            'code',
            'show_time',
            'seat_number',
            'price',
            'is_vip',
        )
