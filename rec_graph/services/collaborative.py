from collections import defaultdict

from rec_graph.models import UserMovieInteraction


def get_similar_users(user):
    user_movies = set(
        UserMovieInteraction.objects.filter(user=user).values_list(
            "movie_id", flat=True
        )
    )

    similarities = []

    for other in (
        UserMovieInteraction.objects.exclude(user=user).values("user").distinct()
    ):
        other_user_id = other["user"]
        other_movies = set(
            UserMovieInteraction.objects.filter(user_id=other_user_id).values_list(
                "movie_id", flat=True
            )
        )

        intersection = user_movies & other_movies
        union = user_movies | other_movies

        if union:
            similarity = len(intersection) / len(union)
            similarities.append((other_user_id, similarity))

    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:5]
