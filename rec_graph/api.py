from django.contrib.auth.models import User
from rest_framework.decorators import api_view
from rest_framework.response import Response

from rec_graph.utils.recommendations import (
    collaborative_recommendations,
    knn_recommendations,
    pagerank_recommendations,
)


@api_view(["GET"])
def pagerank_api(request):
    """Возвращает топ-N фильмов по PageRank"""
    top_n = int(request.GET.get("top_n", 10))
    recommendations = pagerank_recommendations(top_n=top_n)
    return Response(recommendations)


@api_view(["GET"])
def collaborative_api(request):
    """Возвращает топ-N фильмов по коллаборативной фильтрации"""
    user_id = int(request.GET.get("user_id", 1))
    top_n = int(request.GET.get("top_n", 5))
    recommendations = collaborative_recommendations(user_id=user_id, top_n=top_n)
    # Преобразуем в читаемый вид
    result = [
        {"movie_id": movie_id, "score": round(score, 4)}
        for movie_id, score in recommendations
    ]
    return Response(result)


@api_view(["GET"])
def knn_api(request):
    """Возвращает топ-N фильмов по kNN"""
    user_id = int(request.GET.get("user_id", 1))
    top_n = int(request.GET.get("top_n", 5))
    k = int(request.GET.get("k", 2))
    recommendations = knn_recommendations(user_id=user_id, top_n=top_n, k=k)
    result = [
        {"movie_id": movie_id, "score": float(score)}
        for movie_id, score in recommendations
    ]
    return Response(result)
