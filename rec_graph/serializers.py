from rest_framework import serializers

from .models import Movie, UserMovieInteraction


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ["id", "title", "year", "type"]


class InteractionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserMovieInteraction
        fields = ["movie", "viewed", "rating", "liked"]
