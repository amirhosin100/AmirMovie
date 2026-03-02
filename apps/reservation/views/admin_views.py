from rest_framework import generics, permissions

from apps.reservation.models import Reservation
from apps.reservation.serializers.admin_serializer import (
    ReservationAdminSerializer
)


class ReservationAdminListView(generics.ListAPIView):
    queryset = Reservation.objects.all()
    serializer_class = ReservationAdminSerializer
    permission_classes = (permissions.IsAdminUser,)


class ReservationAdminDetailView(generics.RetrieveAPIView):
    queryset = Reservation.objects.all()
    serializer_class = ReservationAdminSerializer
    permission_classes = (permissions.IsAdminUser,)
    lookup_url_kwarg = 'reservation_id'
