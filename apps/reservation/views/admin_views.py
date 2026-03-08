from rest_framework import generics, permissions, views, status
from rest_framework.response import Response

from apps.reservation.models import Reservation
from apps.reservation.schemas import verify_view_schema
from apps.reservation.serializers.admin_serializer import (
    ReservationAdminDetailSerializer
)


class ReservationAdminListView(generics.ListAPIView):
    queryset = Reservation.objects.all()
    serializer_class = ReservationAdminDetailSerializer
    permission_classes = (permissions.IsAdminUser,)


class ReservationAdminDetailView(generics.RetrieveAPIView):
    queryset = Reservation.objects.all()
    serializer_class = ReservationAdminDetailSerializer
    permission_classes = (permissions.IsAdminUser,)
    lookup_url_kwarg = 'reservation_id'


class ReservationVerifyView(views.APIView):
    permission_classes = (permissions.IsAdminUser,)

    @verify_view_schema
    def post(self, request, code):
        try:
            reservation = Reservation.objects.get(code=code)
        except Reservation.DoesNotExist:
            return Response(
                data={
                    "detail": "Reservation with code %s does not exist" % code
                },
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(
            data={
                "reservation_id": reservation.id,
                "detail": "Reservation with code %s already exists" % code
            },
            status=status.HTTP_200_OK
        )


class ReservationCheckView(views.APIView):
    permission_classes = (permissions.IsAdminUser,)
    serializer_class = ReservationAdminDetailSerializer

    def post(self, request, reservation_id):
        try:
            reservation = Reservation.objects.get(pk=reservation_id)
        except Reservation.DoesNotExist:
            return Response(
                data={
                    "detail": "Reservation with code %s does not exist" % reservation_id
                },
                status=status.HTTP_404_NOT_FOUND
            )

        reservation.status = Reservation.ReservationStatus.WATCHED
        reservation.save()
        serializer = ReservationAdminDetailSerializer(reservation)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
