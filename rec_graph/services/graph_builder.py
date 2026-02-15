import networkx as nx

from rec_graph.models import UserMovieInteraction


def build_user_movie_graph():
    G = nx.Graph()

    interactions = UserMovieInteraction.objects.select_related("user", "movie")

    for i in interactions:
        user_node = f"user_{i.user.id}"
        movie_node = f"movie_{i.movie.id}"

        G.add_node(user_node, type="user")
        G.add_node(movie_node, type="movie")

        weight = 1
        if i.rating:
            weight += i.rating / 10
        if i.liked:
            weight += 1

        G.add_edge(user_node, movie_node, weight=weight)

    return G
