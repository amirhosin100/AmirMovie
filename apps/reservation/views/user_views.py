from rest_framework import views, status, permissions, generics
from rest_framework.response import Response

from apps.reservation.models import Reservation
from apps.show_time.models import ShowTime
from apps.reservation.serializers.user_serializers import (
    ReservationUserSerializer,
    ReservationUserDetailSerializer
)


class ReservationUserCreateView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ReservationUserSerializer

    def post(self, request, show_time_id):
        try:
            show_time = ShowTime.objects.get(pk=show_time_id)
        except ShowTime.DoesNotExist:
            return Response(
                data={
                    "detail": "Show time with id %s does not exist" % show_time_id
                },
                status=status.HTTP_404_NOT_FOUND
            )

        if Reservation.objects.filter(
                user=request.user,
                status=Reservation.ReservationStatus.PENDING,
                show_time=show_time
        ).exists():
            return Response(
                data={
                    "detail": "you have a reservation for this show time",
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = ReservationUserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        seat_number = serializer.validated_data['seat_number']

        try:
            reserved = show_time.reserve_seat(seat_number)
        except KeyError :
            return Response(
                data={
                    'detail': "seat with number 200 does not exist",
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not reserved:
            return Response(
                data={
                    "detail": "seat number %s is reserved" % seat_number
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer.save(show_time=show_time, user=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


class ReservationCancelView(views.APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ReservationUserDetailSerializer

    def post(self, request, reservation_id):
        try:
            reservation = Reservation.objects.get(pk=reservation_id, user=request.user)
        except Reservation.DoesNotExist:
            return Response(
                data={
                    "detail": "reservation with id %s does not exist" % reservation_id
                },
                status=status.HTTP_404_NOT_FOUND
            )

        if reservation.status != Reservation.ReservationStatus.PENDING:
            return Response(
                data={
                    "detail": "you cannot cancel the reservation",
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        reservation.status = Reservation.ReservationStatus.CANCELED
        reservation.show_time.unreserved_seat(reservation.seat_number)
        reservation.save()

        return Response(
            data={
                "detail": "reservation with id %s has been cancelled" % reservation_id
            },
            status=status.HTTP_200_OK
        )


class ReservationUserListView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ReservationUserDetailSerializer

    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user)


class ReservationUserDetailView(generics.RetrieveAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ReservationUserDetailSerializer
    lookup_url_kwarg = 'reservation_id'

    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user)
