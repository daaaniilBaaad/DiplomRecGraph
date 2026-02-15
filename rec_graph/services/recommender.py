from rec_graph.models import Movie, UserMovieInteraction

from .collaborative import get_similar_users


def recommend_movies_for_user(user, limit=10):
    similar_users = get_similar_users(user)
    user_seen = set(
        UserMovieInteraction.objects.filter(user=user).values_list(
            "movie_id", flat=True
        )
    )

    recommendations = []

    for user_id, score in similar_users:
        movies = UserMovieInteraction.objects.filter(user_id=user_id).exclude(
            movie_id__in=user_seen
        )

        for m in movies:
            recommendations.append((m.movie, score))

    recommendations.sort(key=lambda x: x[1], reverse=True)

    result = []
    seen = set()
    for movie, _ in recommendations:
        if movie.id not in seen:
            seen.add(movie.id)
            result.append(movie)
        if len(result) >= limit:
            break

    return result
