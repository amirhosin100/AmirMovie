from django.urls import path

from apps.reservation.views.admin_views import (
    ReservationAdminListView,
    ReservationAdminDetailView,
)

app_name = 'admin_reservation'

urlpatterns = [
    path('list/', ReservationAdminListView.as_view(), name='list'),
    path('<reservation_id>/retrieve/', ReservationAdminDetailView.as_view(), name='retrieve'),
]
