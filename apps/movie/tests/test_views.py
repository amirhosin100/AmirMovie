from django.urls import reverse
from django.core.management import call_command
from rest_framework import status
from uuid import uuid4
from base.base_test import TestBaseMovie
from utils.image import create_image
from apps.movie.models import Movie, Genre


class TestBase(TestBaseMovie):

    @classmethod
    def setUpTestData(cls):
        cls.create_url = reverse("movie:create")
        cls.list_url = reverse("movie:list")
        cls.update_url = lambda movie_id: reverse("movie:update", args=(movie_id,))
        cls.retrieve_url = lambda movie_id: reverse("movie:retrieve", args=(movie_id,))
        cls.delete_url = lambda movie_id: reverse("movie:delete", args=(movie_id,))

        cls.image = create_image()
        cls.data = {
            "title": "test title",
            "description": "test description",
            "poster": cls.image,
        }

        cls.genre_list_url = reverse("movie:genre-list")
        cls.genre_create_url = reverse("movie:genre-create")
        cls.genre_update_url = lambda genre_id: reverse("movie:genre-update", args=(genre_id,))
        cls.genre_retrieve_url = lambda genre_id: reverse("movie:genre-retrieve", args=(genre_id,))
        cls.genre_delete_url = lambda genre_id: reverse("movie:genre-delete", args=(genre_id,))

        cls.genre_data = {
            "title": "genre title testing",
        }


class TestMovieListView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.get(
            self.list_url,
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_search(self):
        call_command("search_index", "--rebuild", "-f")
        response = self.client.get(
            self.list_url,
            query_params={"q": self.first_movie_with_genre.title},
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert len(response.data[0]["genres"]) == 2


class TestMovieCreateView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.create_url,
            self.data,
            format="multipart"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert Movie.objects.count() == 2

    def test_with_normal_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.create_url,
            self.data,
            format="multipart"
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert Movie.objects.count() == 2

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.create_url,
            self.data,
            format="multipart"
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert Movie.objects.count() == 3


class TestMovieUpdateView(TestBase):
    def setUp(self):
        image = create_image()
        self.updated_data = {
            "title": "update test title",
            "description": "update test description",
            "poster": image,
        }
        self.movie_id = self.first_movie_with_genre.id

    def test_with_anonymous_user(self):
        response = self.client.patch(
            self.update_url(self.movie_id),
            self.updated_data,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_with_normal_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.patch(
            self.update_url(self.movie_id),
            self.updated_data,
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.patch(
            self.update_url(self.movie_id),
            self.updated_data,
        )
        self.first_movie_with_genre.refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == self.first_movie_with_genre.title
        assert response.data["description"] == self.first_movie_with_genre.description
        assert self.first_movie_with_genre.poster.url in response.data["poster"]

    def test_with_invalid_movie_id(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.patch(
            self.update_url(uuid4()),
            self.updated_data,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestMovieDeleteView(TestBase):
    def setUp(self):
        self.movie_id = self.first_movie_with_genre.id

    def test_with_anonymous_user(self):
        response = self.client.delete(
            self.delete_url(self.movie_id),
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert Movie.objects.count() == 2

    def test_with_normal_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.delete(
            self.delete_url(self.movie_id),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert Movie.objects.count() == 2

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.delete(
            self.delete_url(self.movie_id),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Movie.objects.count() == 1

    def test_with_invalid_movie_id(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.delete(
            self.delete_url(uuid4()),
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestMovieDetailView(TestBase):
    def setUp(self):
        super().setUp()
        self.first_movie_id = self.first_movie_with_genre.id
        self.second_movie_id = self.second_movie_without_genre.id

    def test_first_movie_request(self):
        response = self.client.get(
            self.retrieve_url(self.first_movie_id),
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == self.first_movie_with_genre.title
        assert len(response.data["genres"]) == 2
        assert response.data["genres"][0]["title"] == self.first_movie_with_genre.genres.first().title

        assert len(response.data["cinemas"]) == 1
        assert response.data["cinemas"][0]["title"] == self.cinema.title

        assert response.data["cinemas"][0]["show_times"][0]["id"] == str(self.show_time.id)

    def test_second_movie_request(self):
        response = self.client.get(
            self.retrieve_url(self.second_movie_id),
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == self.second_movie_without_genre.title
        assert len(response.data["genres"]) == 0


class TestGenreListView(TestBase):
    def test_correct_request(self):
        response = self.client.get(
            self.genre_list_url,
        )
        assert response.status_code == status.HTTP_200_OK


class TestGenreDetailView(TestBase):
    def test_with_correct_request(self):
        response = self.client.get(
            self.genre_retrieve_url(self.first_genre.id),
        )
        assert response.status_code == status.HTTP_200_OK
        assert "movies" in response.data

    def test_with_incorrect_genre_id(self):
        response = self.client.get(
            self.genre_retrieve_url(uuid4()),
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

class TestGenreCreateView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.post(
            self.genre_create_url,
            self.genre_data,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert Genre.objects.count() == 2

    def test_with_normal_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.post(
            self.genre_create_url,
            self.genre_data,
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert Genre.objects.count() == 2

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.post(
            self.genre_create_url,
            self.genre_data,
        )
        assert response.status_code == status.HTTP_201_CREATED
        assert Genre.objects.count() == 3


class TestGenreUpdateView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.put(
            self.genre_update_url(self.first_genre.id),
            self.genre_data,
        )
        self.first_genre.refresh_from_db()
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert self.first_genre.title != self.data["title"]

    def test_with_normal_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.put(
            self.genre_update_url(self.first_genre.id),
            self.genre_data,
        )
        self.first_genre.refresh_from_db()
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert self.first_genre.title != self.data["title"]

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.put(
            self.genre_update_url(self.first_genre.id),
            self.genre_data,
        )
        self.first_genre.refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert self.first_genre.title == self.genre_data["title"]

    def test_with_incorrect_genre_id(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.put(
            self.genre_update_url(uuid4()),
            self.genre_data,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

class TestGenreDeleteView(TestBase):
    def test_with_anonymous_user(self):
        response = self.client.delete(
            self.genre_delete_url(self.first_genre.id),
            self.genre_data,
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert Genre.objects.count() == 2

    def test_with_normal_user(self):
        self.client.force_authenticate(self.normal_user)
        response = self.client.delete(
            self.genre_delete_url(self.first_genre.id),
            self.genre_data,
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert Genre.objects.count() == 2

    def test_with_super_user(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.delete(
            self.genre_delete_url(self.first_genre.id),
            self.genre_data,
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Genre.objects.count() == 1

    def test_with_incorrect_genre_id(self):
        self.client.force_authenticate(self.super_user)
        response = self.client.delete(
            self.genre_delete_url(uuid4()),
            self.genre_data,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND