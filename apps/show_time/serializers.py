from rest_framework import serializers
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
            'expired',
            'description'
        )
        read_only_fields = (
            'cinema',
            'movie',
            'id',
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