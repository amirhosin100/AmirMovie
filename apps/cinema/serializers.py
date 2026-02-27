from rest_framework import serializers
from apps.cinema.models import Cinema


class CinemaListCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cinema
        fields = (
            'id',
            'title',
            'description',
            'created_at',
        )
        read_only_fields = (
            'id',
            'created_at',
        )

class CinemaDetailSerializer(serializers.ModelSerializer):
    # TODO add the movies field
    class Meta:
        model = Cinema
        fields = (
            'id',
            'title',
            'description',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'id',
            'created_at',
            'updated_at',
        )