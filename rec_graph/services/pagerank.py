import networkx as nx

from .graph_builder import build_user_movie_graph


def get_top_movies_by_pagerank(limit=10):
    G = build_user_movie_graph()
    pr = nx.pagerank(G, weight="weight")

    movie_scores = {
        node: score for node, score in pr.items() if node.startswith("movie_")
    }

    sorted_movies = sorted(movie_scores.items(), key=lambda x: x[1], reverse=True)
    return sorted_movies[:limit]
