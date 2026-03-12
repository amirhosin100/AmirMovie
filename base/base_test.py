import shutil
import os
from rest_framework.test import APITestCase
from django.test import override_settings
from django.conf import settings

from apps.cinema.models import Cinema
from apps.movie.models import Movie, Genre
from apps.reservation.models import Reservation
from apps.user.models import User
from apps.show_time.models import ShowTime

TEST_MEDIA_ROOT = settings.MEDIA_ROOT / 'test_media'


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class TestBase(APITestCase):

    def tearDown(self):
        if os.path.exists(TEST_MEDIA_ROOT):
            shutil.rmtree(TEST_MEDIA_ROOT)

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # create two users
        cls.normal_user = User.objects.create_user(username='normal_user')
        cls.super_user = User.objects.create_superuser(username='super_user')


class TestBaseMovie(TestBase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # create two movies
        cls.first_movie_with_genre = Movie.objects.create(
            title='movie_with_genre',
        )
        cls.second_movie_without_genre = Movie.objects.create(
            title='second_movie_without_genre',
        )
        # create two genre
        cls.first_genre = Genre.objects.create(
            title='first_genre',
        )
        cls.second_genre = Genre.objects.create(
            title='second_genre',
        )

        cls.first_genre.movies.add(cls.first_movie_with_genre)
        cls.second_genre.movies.add(cls.first_movie_with_genre)

        cls.cinema = Cinema.objects.create(
            title='test cinema',
            description='test cinema description',
        )

    def setUp(self):
        self.show_time = ShowTime.objects.create(
            movie=self.first_movie_with_genre,
            cinema=self.cinema,
            empty_seats=100,
            vip_seat_price=30,
            normal_seat_price=20,
            number_of_normal_seats=100,
            number_of_vip_seats=20
        )


class TestBaseCinema(TestBase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.cinema_1 = Cinema.objects.create(
            title='cinema_1',
            description='test cinema_1 description',
        )

        cls.cinema_2 = Cinema.objects.create(
            title='cinema_2',
            description='test cinema_2 description',
        )


class TestBaseShowTime(TestBaseMovie):
    pass


class TestBaseReservation(TestBaseShowTime):
    def setUp(self):
        super().setUp()
        self.other_user = User.objects.create_user(username='other_user')
        self.reservation = Reservation.objects.create(
            user=self.normal_user,
            show_time=self.show_time,
            seat_number=1,
        )
        self.other_reservation = Reservation.objects.create(
            user=self.other_user,
            show_time=self.show_time,
            seat_number=2,
        )
