from django.db import models
from base.base_model import BaseModel


class Cinema(BaseModel):
    title = models.CharField(
        max_length=100
    )
    movies = models.ManyToManyField(
        'movie.Movie',
        through='show_time.ShowTime'
    )

    description = models.TextField()

    class Meta:
        db_table = 'cinema'
        indexes = [
            models.Index(fields=['title']),
        ]
        ordering = ['title']

    def __str__(self):
        return self.title
