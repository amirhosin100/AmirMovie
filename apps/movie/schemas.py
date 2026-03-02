from drf_spectacular.utils import extend_schema, extend_schema_field
from rest_framework import serializers

from apps.movie.serializers import MovieDetailSerializer
from apps.cinema.serializers import CinemaDetailSerializer
from apps.show_time.serializers import ShowTimeSimpleSerializer


# override classes
class CinemaDetailSchemaSerializer(CinemaDetailSerializer):
    show_times = serializers.SerializerMethodField()

    class Meta(CinemaDetailSerializer.Meta):
        fields = CinemaDetailSerializer.Meta.fields + ('show_times',)

    @extend_schema_field(ShowTimeSimpleSerializer(many=True))
    def get_show_times(self, obj):
        pass


class MovieDetailSchemaSerializer(MovieDetailSerializer):

    @extend_schema_field(CinemaDetailSchemaSerializer(many=True))
    def get_cinemas(self, obj):
        pass


movie_detail_schema = extend_schema(
    responses={
        "200": MovieDetailSchemaSerializer,
    }
)
