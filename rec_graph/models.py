from django.contrib.auth.models import User
from django.db import models


class Genre(models.Model):
    """Жанры фильмов и сериалов"""

    name = models.CharField(max_length=100, unique=True, verbose_name="Жанр")

    def __str__(
        self,
    ):  # метод для отображения названия жанра в админке вместо объекта ЖАНР №987643.
        return self.name


class Movie(models.Model):
    """Фильмы или Сериалы"""

    MOVIE = "movie"
    SERIES = "series"

    TYPE_CHOICES = [
        (MOVIE, "Фильм"),
        (SERIES, "Сериал"),
    ]

    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    year = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="Год выпуска"
    )
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default=MOVIE)
    genres = models.ManyToManyField(Genre, related_name="movies")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class UserMovieInteraction(models.Model):
    """Взаимодействие пользователя с фильмом/сериалом"""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="interactions",
        verbose_name="Пользователь",
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="interactions",
        verbose_name="Фильм",
    )

    viewed = models.BooleanField(default=False, verbose_name="Просмотрено")
    rating = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name="Оценка 1-10"
    )
    liked = models.BooleanField(default=False, verbose_name="Нравится")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        unique_together = ("user", "movie")

    def __str__(self):
        return f"{self.user.username} -> {self.movie.title}"


# class Interaction(models.Model):
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
#     movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
#     rating = models.IntegerField(null=True, blank=True)
#     liked = models.BooleanField(default=False)
#     viewed = models.BooleanField(default=False)
#     timestamp = models.DateTimeField(auto_now_add=True)
#
#     class Meta:
#         unique_together = ("user", "movie")
#
#     def __str__(self):
#         return f"{self.user.username} - {self.movie.title}"
