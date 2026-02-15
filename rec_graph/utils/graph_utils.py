import networkx as nx

from rec_graph.models import UserMovieInteraction


def build_graph(interactions=None):
    """Построение графа пользователей и фильмов"""
    if interactions is None:
        interactions = UserMovieInteraction.objects.all()

    G = nx.Graph()

    for inter in interactions:
        user_node = f"user:{inter.user_id}"
        movie_node = f"movie:{inter.movie.id}"

        G.add_node(user_node, type="user")
        G.add_node(movie_node, type="movie")

        weight = 0
        if inter.viewed:
            weight += 1
        if inter.liked:
            weight += 2
        if inter.rating:
            weight += inter.rating / 2

        G.add_edge(user_node, movie_node, weight=weight)

    return G


def get_graph():
    """Получаем граф из базы данных."""
    interactions = UserMovieInteraction.objects.all()
    return build_graph(interactions)
