from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from apps.movie.models import Genre, Movie
from apps.cinema.serializers import CinemaDetailSerializer
from apps.show_time.serializers import ShowTimeSimpleSerializer


class GenreListCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = (
            'title',
            'id'
        )
        read_only_fields = ('id',)


class MovieSerializer(serializers.ModelSerializer):
    genres = GenreListCreateSerializer(many=True, read_only=True)

    class Meta:
        model = Movie
        fields = (
            'id',
            'title',
            'poster',
            'genres',
            'description',
        )
        read_only_fields = ('id',)


class GenreDetailSerializer(serializers.ModelSerializer):
    movies = MovieSerializer(many=True, read_only=True)

    class Meta:
        model = Genre
        fields = (
            'title',
            'movies',
            'id'
        )
        read_only_fields = ('id',)


class MovieDetailSerializer(serializers.ModelSerializer):
    cinemas = serializers.SerializerMethodField()
    genres = GenreListCreateSerializer(many=True, read_only=True)

    class Meta:
        model = Movie
        fields = (
            'id',
            'title',
            'poster',
            'genres',
            'description',
            'created_at',
            'cinemas',
        )

    def get_cinemas(self, obj):
        cinemas = obj.cinemas.distinct()
        serializer = CinemaDetailSerializer(
            instance=cinemas,
            many=True,
            read_only=True,
        )
        data = serializer.data
        #add show_times
        for i in range(len(data)):
            data[i]['show_times'] = []
            for show_time in obj.show_times.all():
                if str(show_time.cinema.id) == data[i].get('id'):
                    serializer = ShowTimeSimpleSerializer(show_time)
                    data[i]['show_times'].append(serializer.data)

        return data
