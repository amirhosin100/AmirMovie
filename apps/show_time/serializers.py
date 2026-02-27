from rest_framework import serializers
from apps.show_time.models import ShowTime


class ShowTimeSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShowTime
        fields = [
            'date',
            'empty_seats',
            'normal_seat_price',
            'vip_seat_price',
        ]