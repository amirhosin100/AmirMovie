from django.urls import path
from apps.reservation.views.user_views import (
    ReservationUserCreateView
)

app_name = 'user_reservation'

urlpatterns = [
    path('create/<show_time_id>/', ReservationUserCreateView.as_view(), name='create'),
]
