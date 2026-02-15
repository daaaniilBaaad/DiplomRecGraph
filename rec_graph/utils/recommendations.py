import networkx as nx
import numpy as np
from sklearn.neighbors import NearestNeighbors

from rec_graph.models import UserMovieInteraction, Movie, User
from rec_graph.utils.collaborative import collaborative_recommendations
from rec_graph.utils.graph_utils import get_graph


def pagerank_recommendations(top_n=10):
    """Возвращает топ-N фильмов по PageRank."""
    G = get_graph()

    if G.number_of_nodes() == 0:
        return []

    pr = nx.pagerank(G, weight="weight")

    # Берем только фильмы
    movie_scores = {
        node: score
        for node, score in pr.items()
        if G.nodes[node].get("type") == "movie"
    }

    # Сортируем по убыванию
    top_movies = sorted(movie_scores.items(), key=lambda x: x[1], reverse=True)[:top_n]

    result = []
    for node, score in top_movies:
        movie_id = int(node.split(":")[1])
        movie = Movie.objects.get(id=movie_id)
        result.append({"id": movie.id, "title": movie.title, "score": round(score, 4)})
    return result


def knn_recommendations(user_id, top_n=5, k=2):
    """
    Рекомендуем фильмы пользователю на основе k ближайших соседей.

    Параметры:
        user_id: int - ID пользователя
        top_n: int - сколько фильмов рекомендовать
        k: int - число ближайших соседей для поиска
    Возвращает:
        Список кортежей: [(movie_id, score), ...]
    """

    # Получаем всех пользователей и фильмы
    users = list(User.objects.all())
    movies = list(Movie.objects.all())

    # Создаём матрицу "пользователь x фильм" с оценками liked/viewed
    user_index = {user.id: idx for idx, user in enumerate(users)}
    movie_index = {movie.id: idx for idx, movie in enumerate(movies)}

    R = np.zeros((len(users), len(movies)))  # матрица рейтингов

    interactions = UserMovieInteraction.objects.filter(liked=True)
    for inter in interactions:
        u_idx = user_index[inter.user.id]
        m_idx = movie_index[inter.movie.id]
        R[u_idx, m_idx] = 1  # можно использовать weight из build_graph

    # Проверяем, есть ли у пользователя данные
    if user_id not in user_index:
        return []

    # Обучаем NearestNeighbors
    knn = NearestNeighbors(
        n_neighbors=k + 1, metric="cosine"
    )  # +1, потому что пользователь включается
    knn.fit(R)

    u_idx = user_index[user_id]
    distances, indices = knn.kneighbors([R[u_idx]])

    # Берём соседей, исключая самого пользователя
    neighbor_idxs = indices[0][1:]

    # Суммируем оценки фильмов соседей
    scores = np.sum(R[neighbor_idxs], axis=0)

    # Исключаем фильмы, которые пользователь уже лайкнул
    scores[R[u_idx] > 0] = 0

    # Получаем top_n фильмов
    top_movie_idxs = np.argsort(-scores)[:top_n]

    recommendations = [
        (movies[idx].id, scores[idx]) for idx in top_movie_idxs if scores[idx] > 0
    ]

    return recommendations


def knn_recommendations_titles(user_id, top_n=5, k=2):
    """
    Рекомендуем фильмы пользователю на основе k ближайших соседей и возвращаем их названия.

    Параметры:
        user_id: int - ID пользователя
        top_n: int - сколько фильмов рекомендовать
        k: int - число ближайших соседей для поиска
    Возвращает:
        Список кортежей: [(название фильма, score), ...]
    """
    # Получаем рекомендации по ID
    recs = knn_recommendations(user_id, top_n, k)

    # Преобразуем ID в названия
    result = [(Movie.objects.get(id=mid).title, float(score)) for mid, score in recs]

    return result
