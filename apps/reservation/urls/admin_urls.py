from django.urls import path

from apps.reservation.views.admin_views import (
    ReservationAdminListView,
    ReservationAdminDetailView,
    ReservationCheckView,
    ReservationVerifyView
)

app_name = 'admin_reservation'

urlpatterns = [
    path('list/', ReservationAdminListView.as_view(), name='list'),
    path('<uuid:reservation_id>/retrieve/', ReservationAdminDetailView.as_view(), name='retrieve'),
    path('<str:code>/verify/', ReservationVerifyView.as_view(), name='verify'),
    path('<uuid:reservation_id>/check/', ReservationCheckView.as_view(), name='check'),
]
