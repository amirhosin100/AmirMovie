from django.urls import path

from apps.reservation.views.admin_views import (
    ReservationAdminListView,
    ReservationAdminDetailView,
)

app_name = 'admin_reservation'

urlpatterns = [
    path('list/', ReservationAdminListView.as_view(), name='list'),
    path('retrieve/<reservation_id>/', ReservationAdminDetailView.as_view(), name='retrieve'),
]
