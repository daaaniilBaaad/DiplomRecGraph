from django.db.models import Avg, Count

from ..models import Movie


def get_popular_movies():
    return Movie.objects.annotate(
        avg_rating=Avg("interactions__rating"), views=Count("interactions")
    ).order_by("-avg_rating", "-views")[:10]
