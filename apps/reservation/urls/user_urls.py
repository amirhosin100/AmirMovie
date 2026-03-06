from django.urls import path
from apps.reservation.views.user_views import (
    ReservationUserCreateView,
    ReservationUserListView,
    ReservationUserDetailView,
    ReservationCancelView
)

app_name = 'user_reservation'

urlpatterns = [
    path('<str:show_time_id>/create/', ReservationUserCreateView.as_view(), name='create'),
    path('list/', ReservationUserListView.as_view(), name='list'),
    path('<str:reservation_id>/retrieve/', ReservationUserDetailView.as_view(), name='retrieve'),
    path('<str:reservation_id>/cancel/', ReservationCancelView.as_view(), name='cancel'),
]
