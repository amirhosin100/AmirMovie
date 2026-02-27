from rest_framework import generics

from core.permissions.common_permissions import IsAdminOrReadOnly
from apps.cinema.models import Cinema
from apps.cinema.serializers import (
    CinemaListCreateSerializer,
    CinemaDetailSerializer
)


class CinemaListCreateView(generics.ListCreateAPIView):
    queryset = Cinema.objects.all()
    serializer_class = CinemaListCreateSerializer
    permission_classes = (IsAdminOrReadOnly,)
    lookup_url_kwarg = 'cinema_id'


class CinemaDetailUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Cinema.objects.all()
    serializer_class = CinemaDetailSerializer
    permission_classes = (IsAdminOrReadOnly,)
    lookup_url_kwarg = 'cinema_id'
