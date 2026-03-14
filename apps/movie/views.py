from rest_framework import generics, views, permissions, status
from rest_framework.response import Response
from django.db.models import Prefetch
import logging

from apps.movie.models import Genre, Movie
from apps.movie.documents import MovieDocument
from apps.movie.schemas import movie_detail_schema
from core.permissions.common_permissions import IsAdminOrReadOnly
from apps.show_time.models import ShowTime
from apps.movie.schemas import movie_detail_schema
from apps.movie.serializers import (
    MovieSerializer,
    MovieDetailSerializer,
    GenreListCreateSerializer,
    GenreDetailSerializer,
)

logger = logging.getLogger(__name__)


class GenreListCreateView(generics.ListCreateAPIView):
    queryset = Genre.objects.all()
    serializer_class = GenreListCreateSerializer
    permission_classes = (IsAdminOrReadOnly,)


class GenreRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    lookup_url_kwarg = 'genre_id'
    queryset = Genre.objects.prefetch_related("movies")
    serializer_class = GenreDetailSerializer
    permission_classes = (IsAdminOrReadOnly,)


class MovieCreateView(generics.CreateAPIView):
    queryset = Movie.objects.prefetch_related('genres')
    serializer_class = MovieSerializer
    permission_classes = (IsAdminOrReadOnly,)


class MovieListView(views.APIView):
    serializer_class = MovieSerializer
    document = MovieDocument
    permission_classes = (permissions.AllowAny,)

    def get(self, request):
        data = []
        if search_query := self.request.GET.get('q'):
            query_set = self.document.search().query(
                'multi_match',
                query=search_query,
                fields=('title',),
                fuzziness=2,
            )
            for result in query_set:
                row = {
                    "id": result.meta.id,
                    "title": result.title,
                    "description": result.description,
                    "poster": result.poster,
                    "genres": [],
                }
                for genre in result.genres:
                    row["genres"].append(
                        {
                            "id":genre.id,
                            "title":genre.title,
                        }
                    )
                data.append(row)
        else:
            query_set = Movie.objects.prefetch_related('genres')
            serializer = MovieSerializer(query_set, many=True)
            data = serializer.data

        return Response(
            data=data,
            status=status.HTTP_200_OK,
        )


class MovieUpdateDestroyView(generics.GenericAPIView,
                             generics.mixins.UpdateModelMixin,
                             generics.mixins.DestroyModelMixin):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = (permissions.IsAdminUser,)
    lookup_url_kwarg = 'movie_id'

    def put(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)


class MovieRetrieveView(views.APIView):
    permission_classes = (permissions.AllowAny,)

    @movie_detail_schema
    def get(self, request, movie_id):
        try:
            movie = Movie.objects.prefetch_related(
                Prefetch(
                    'show_times',
                    queryset=ShowTime.objects.select_related('cinema')
                )
            ).get(pk=movie_id)
        except Movie.DoesNotExist:
            logger.error("movie with id %s dose not exist" % movie_id)
            return Response(
                data={
                    "detail": "movie with id %s dose not exist" % movie_id
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = MovieDetailSerializer(movie)

        return Response(
            serializer.data,
        )
