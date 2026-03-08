from rest_framework import serializers
from rest_framework.serializers import ValidationError

from apps.show_time.models import ShowTime


class ShowTimeSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShowTime
        fields = (
            'id',
            'date',
            'empty_seats',
            'normal_seat_price',
            'vip_seat_price',
        )


class ShowTimeDetailSerializer(serializers.ModelSerializer):
    cinema_name = serializers.SerializerMethodField(read_only=True)
    movie_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ShowTime
        fields = (
            'id',
            'cinema',
            'cinema_name',
            'movie',
            'movie_name',
            'date',
            'empty_seats',
            'normal_seat_price',
            'vip_seat_price',
            'number_of_normal_seats',
            'number_of_vip_seats',
            'expired',
            'description'
        )
        read_only_fields = (
            'cinema',
            'movie',
            'id',
            'empty_seats',
            'expired',
            'description',
        )

    def get_cinema_name(self, obj):
        return obj.cinema.title

    def get_movie_name(self, obj):
        return obj.movie.title


class ShowTimeCreateSerializer(ShowTimeDetailSerializer):
    cinema_id = serializers.UUIDField(write_only=True)
    movie_id = serializers.UUIDField(write_only=True)

    class Meta(ShowTimeDetailSerializer.Meta):
        fields = ShowTimeDetailSerializer.Meta.fields + (
            'cinema_id',
            'movie_id',
        )

    def validate_number_of_normal_seats(self, value):
        if not(200 >= value >= 20) :
            raise ValidationError("normal_seats should be between 200 and 20")
        return value

    def validate_number_of_vip_seats(self, value):
        if value > 200:
            raise ValidationError("Invalid value for 'number_of_vip_seats' field")
        return value
