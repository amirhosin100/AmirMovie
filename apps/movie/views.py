from rest_framework import generics, views, permissions
from rest_framework.response import Response
from django.db.models import Prefetch

from apps.movie.models import Genre, Movie
from core.permissions.common_permissions import IsAdminOrReadOnly
from apps.show_time.models import ShowTime
from apps.movie.schemas import movie_detail_schema
from apps.movie.serializers import (
    MovieSerializer,
    MovieDetailSerializer,
    GenreListCreateSerializer,
    GenreDetailSerializer,
)


class GenreListCreateView(generics.ListCreateAPIView):
    queryset = Genre.objects.all()
    serializer_class = GenreListCreateSerializer
    permissions_classes = (IsAdminOrReadOnly,)


class GenreRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    lookup_url_kwarg = 'genre_id'
    queryset = Genre.objects.all()
    serializer_class = GenreDetailSerializer
    permissions_classes = (IsAdminOrReadOnly,)


class MovieListCreateView(generics.ListCreateAPIView):
    queryset = Movie.objects.prefetch_related('genres')
    serializer_class = MovieSerializer
    permissions_classes = (IsAdminOrReadOnly,)


class MovieUpdateDestroyView(generics.GenericAPIView,
                             generics.mixins.UpdateModelMixin,
                             generics.mixins.DestroyModelMixin):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permissions_classes = (permissions.IsAdminUser,)
    lookup_url_kwarg = 'movie_id'

    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)


class MovieRetrieveView(views.APIView):
    permissions_classes = (permissions.AllowAny,)

    @movie_detail_schema
    def get(self, request, movie_id):
        movie = Movie.objects.prefetch_related(
            Prefetch(
                'show_times',
                queryset=ShowTime.objects.select_related('cinema')
            )
        ).get(pk=movie_id)

        serializer = MovieDetailSerializer(movie)

        return Response(
            serializer.data,
        )
