from django.urls import path
from .views import (
    GenreListCreateView,
    GenreRetrieveUpdateDestroyView,
    MovieUpdateDestroyView,
    MovieRetrieveView,
    MovieListCreateView
)

app_name = 'movie'

urlpatterns = [
    path(
        'list/',
        MovieListCreateView.as_view(http_method_names=['get']),
        name='list-create'
    ),
    path(
        'create/',
        MovieListCreateView.as_view(http_method_names=['post']),
        name='create',
    ),
    path(
        '<str:movie_id>/update/',
        MovieUpdateDestroyView.as_view(http_method_names=['put', 'patch']),
        name='update'
    ),
    path(
        '<str:movie_id>/delete/',
        MovieUpdateDestroyView.as_view(http_method_names=['delete']),
        name='delete'
    ),
    path(
        '<str:movie_id>/retrieve/',
        MovieRetrieveView.as_view(),
        name='retrieve'
    ),

    # Genre
    path(
        'genre/list/',
        GenreListCreateView.as_view(http_method_names=['get']),
        name='genre-list'
    ),
    path(
        'genre/create/',
        GenreListCreateView.as_view(http_method_names=['post']),
        name='genre-create'
    ),
    path(
        'genre/<str:movie_id>/update/',
        GenreRetrieveUpdateDestroyView.as_view(http_method_names=['put', 'patch']),
        name='genre-update'
    ),
    path(
        'genre/<str:movie_id>/delete/',
        GenreRetrieveUpdateDestroyView.as_view(http_method_names=['delete']),
        name='genre-delete'
    ),
    path(
        'genre/<str:movie_id>/retrieve/',
        GenreRetrieveUpdateDestroyView.as_view(http_method_names=['get']),
        name='genre-retrieve'
    ),
]
