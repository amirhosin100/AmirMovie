from rest_framework import generics, views, permissions, status
from rest_framework.response import Response

from apps.movie.models import Movie
from apps.show_time.models import ShowTime
from apps.cinema.models import Cinema
from apps.show_time.serializers import (
    ShowTimeDetailSerializer,
    ShowTimeCreateSerializer
)


class ShowTimeDetailView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAdminUser,)
    queryset = ShowTime.objects.select_related('movie', 'cinema')
    serializer_class = ShowTimeDetailSerializer
    lookup_url_kwarg = 'show_time_id'


class ShowTimeCreateView(views.APIView):
    permission_classes = (permissions.IsAdminUser,)
    serializer_class = ShowTimeCreateSerializer

    def post(self, request, *args, **kwargs):

        serializer = ShowTimeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        movie_id = serializer.validated_data.get('movie_id')
        cinema_id = serializer.validated_data.get('cinema_id')

        try:
            movie = Movie.objects.get(pk=movie_id)
        except Movie.DoesNotExist:
            return Response(
                data={
                    "detail": f"Movie with id {movie_id} does not exist",
                },
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            cinema = Cinema.objects.get(pk=cinema_id)
        except Movie.DoesNotExist:
            return Response(
                data={
                    "detail": f"Cinema with id {cinema_id} does not exist",
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer.save(movie=movie, cinema=cinema)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
