import networkx as nx
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.db.models import Count
from django.shortcuts import redirect, render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rec_graph.forms import RegisterForm
from rec_graph.models import Movie, UserMovieInteraction
from rec_graph.serializers import InteractionSerializer
from rec_graph.services.recommender import recommend_movies_for_user
from rec_graph.utils.collaborative import collaborative_recommendations
from rec_graph.utils.graph_utils import get_graph
from rec_graph.utils.recommendations import (
    knn_recommendations,
    pagerank_recommendations,
)


def home(request):
    return render(request, "rec_graph/home.html")


def movie_list(request):
    movies = Movie.objects.all()
    return render(request, "rec_graph/movie_list.html", {"movies": movies})


@login_required
def profile(request):
    interactions = UserMovieInteraction.objects.filter(user=request.user)
    movies = Movie.objects.all()
    return render(
        request, "profile.html", {"interactions": interactions, "movies": movies}
    )


@login_required
def stats_view(request):
    # 1. Топ-5 популярных фильмов (по количеству взаимодействий)
    popular_movies = Movie.objects.annotate(
        interactions_count=Count("interactions")
    ).order_by("-interactions_count")[:5]

    # 2. PageRank по графу
    G = get_graph()
    pr_top5 = []
    if G.number_of_nodes() > 0:
        pr_scores = nx.pagerank(G, weight="weight")
        # фильтруем только фильмы
        pr_scores = {
            node: score
            for node, score in pr_scores.items()
            if G.nodes[node].get("type") == "movie"
        }
        # сортируем по убыванию и берём топ-5
        pr_top5 = sorted(pr_scores.items(), key=lambda x: x[1], reverse=True)[:5]
        pr_top5 = [
            {
                "title": Movie.objects.get(id=int(node.split(":")[1])).title,
                "score": score,
            }
            for node, score in pr_top5
        ]

    # 3. Самые активные пользователи (по количеству оценок/лайков)
    top_users = (
        UserMovieInteraction.objects.values("user__username")
        .annotate(total_interactions=Count("id"))
        .order_by("-total_interactions")[:5]
    )

    return render(
        request,
        "rec_graph/stats.html",
        {
            "popular_movies": popular_movies,
            "pr_top5": pr_top5,
            "top_users": top_users,
        },
    )


@login_required
def recommendations(request):
    user_id = request.user.id
    top_n = 5

    # PageRank
    pagerank_rec = pagerank_recommendations(top_n=top_n)

    # kNN
    knn_rec = knn_recommendations(user_id=user_id, top_n=top_n, k=2)

    # Преобразуем к виду {"id":..., "title":..., "score":...}
    knn_rec_formatted = [
        {
            "id": movie_id,
            "title": Movie.objects.get(id=movie_id).title,
            "score": float(score),
        }
        for movie_id, score in knn_rec
    ]

    # Collaborative
    collab_rec = collaborative_recommendations(user_id=user_id, top_n=top_n)
    collab_rec_formatted = [
        {
            "id": movie_id,
            "title": Movie.objects.get(id=movie_id).title,
            "score": float(score),
        }
        for movie_id, score in collab_rec
    ]

    # Объединяем все рекомендации
    recommended = {
        "pagerank": pagerank_rec,
        "knn": knn_rec_formatted,
        "collaborative": collab_rec_formatted,
    }

    return render(request, "recommendations.html", {"recommended": recommended})


class RecommendationView(APIView):
    """эндпоинт для рекомендаций"""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        movies = recommend_movies_for_user(request.user)
        data = [
            {"id": movie.id, "title": movie.title, "year": movie.year}
            for movie in movies
        ]
        return Response(data, status=status.HTTP_200_OK)


class RateMovieView(APIView):
    """Энпоинт по добавлению оценки фильму пользователями"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = InteractionSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)

        UserMovieInteraction.objects.update_or_create(
            user=request.user,
            movie=serializer.validated_data["movie"],
            defaults={
                "rating": serializer.validated_data.get("rating"),
                "viewed": serializer.validated_data.get("viewed", False),
                "liked": serializer.validated_data.get("liked", False),
            },
        )

        return Response(
            {"status": "ok", "message": "Оценка сохранена"},
        )


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})


def graph_view(request):
    G = get_graph()
    nodes = list(G.nodes(data=True))
    edges = list(G.edges(data=True))

    return render(
        request, "rec_graph/graph_test.html", {"nodes": nodes, "edges": edges}
    )

def get_cached_recommendations(user, limit=10):
    cache_key = f"recommendations_{user.id}_{limit}"
    recommendations = cache.get(cache_key)

    if recommendations is None:
        recommendations = recommend_movies_for_user(user, limit=limit)
        cache.set(cache_key, recommendations, timeout=60 * 1)

    return recommendations
