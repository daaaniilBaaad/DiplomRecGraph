from django.contrib.auth import views as auth_views
from django.urls import path

from . import api, views
from .views import RateMovieView, RecommendationView

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "api/recommendations/", RecommendationView.as_view(), name="api_recommendations"
    ),
    path("api/rate/", RateMovieView.as_view(), name="rate_movie"),
    path("movies/", views.movie_list, name="movies_list"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("recommendations/", views.recommendations, name="recommendations"),
    path("graph/", views.graph_view, name="graph_view"),
    path("api/recommendations/pagerank/", api.pagerank_api, name="pagerank_api"),
    path(
        "api/recommendations/collaborative/",
        api.collaborative_api,
        name="collaborative_api",
    ),
    path("api/recommendations/knn/", api.knn_api, name="knn_api"),
    path("stats/", views.stats_view, name="stats"),
]
