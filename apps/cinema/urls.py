from django.urls import path

from apps.cinema.views import (
    CinemaListCreateView,
    CinemaDetailUpdateDestroyView
)

app_name = 'cinema'

urlpatterns = [
    path(
        'list/',
        CinemaListCreateView.as_view(http_method_names=['get']),
        name='list'
    ),
    path(
        'create/',
        CinemaListCreateView.as_view(http_method_names=['post']),
        name='create'
    ),
    path(
        '<str:cinema_id>/update/',
        CinemaDetailUpdateDestroyView.as_view(http_method_names=['put', 'patch']),
        name='update'
    ),
    path(
        '<str:cinema_id>/delete/',
        CinemaDetailUpdateDestroyView.as_view(http_method_names=['delete']),
        name='delete'
    ),
    path(
        '<str:cinema_id>/retrieve/',
        CinemaDetailUpdateDestroyView.as_view(http_method_names=['get']),
        name='retrieve'
    ),
]
