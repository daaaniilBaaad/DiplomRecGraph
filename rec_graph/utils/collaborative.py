import math
from collections import defaultdict

from rec_graph.models import UserMovieInteraction


def cosine_similarity(v1, v2):
    """Косинусная похожесть двух словарей {movie_id: weight}"""
    common = set(v1.keys()) & set(v2.keys())
    num = sum(v1[m] * v2[m] for m in common)

    sum1 = sum(v1[m] ** 2 for m in v1)
    sum2 = sum(v2[m] ** 2 for m in v2)

    denom = math.sqrt(sum1) * math.sqrt(sum2)
    return num / denom if denom else 0


def collaborative_recommendations(user_id, top_n=5):
    interactions = UserMovieInteraction.objects.select_related("movie", "user")

    # user -> {movie: weight}
    user_ratings = defaultdict(dict)

    for inter in interactions:
        weight = 0
        if inter.viewed:
            weight += 1
        if inter.liked:
            weight += 2
        if inter.rating:
            weight += inter.rating

        user_ratings[inter.user_id][inter.movie_id] = weight

    if user_id not in user_ratings:
        return []

    target_vector = user_ratings[user_id]

    similarities = []
    for other_user, vector in user_ratings.items():
        if other_user == user_id:
            continue
        sim = cosine_similarity(target_vector, vector)
        if sim > 0:
            similarities.append((other_user, sim))

    similarities.sort(key=lambda x: x[1], reverse=True)

    recommendations = defaultdict(float)

    for other_user, sim in similarities:
        for movie_id, weight in user_ratings[other_user].items():
            if movie_id not in target_vector:
                recommendations[movie_id] += sim * weight

    ranked = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)

    return ranked[:top_n]
