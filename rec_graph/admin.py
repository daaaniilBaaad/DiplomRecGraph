from django.contrib import admin

from .models import Genre, Movie, UserMovieInteraction


# Модель жанров
@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


# Модель фильмов
@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "year", "type")
    list_filter = ("type", "genres")
    search_fields = ("title",)
    filter_horizontal = ("genres",)  # удобный выбор жанров


# Модель взаимодействий пользователя (просмотры, оценки)
@admin.register(UserMovieInteraction)
class UserMovieInteractionAdmin(admin.ModelAdmin):
    list_display = ("user", "movie", "viewed", "liked", "rating", "created_at")
    list_filter = ("viewed", "liked")
    search_fields = ("user__username", "movie__title")
