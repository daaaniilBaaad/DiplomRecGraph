from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from rec_graph.models import Genre, Movie, UserMovieInteraction
from rec_graph.utils.collaborative import collaborative_recommendations
from rec_graph.utils.recommendations import (
    knn_recommendations,
    pagerank_recommendations,
)


class RecGraphTestCase(TestCase):
    def setUp(self):
        # Создаем пользователей
        self.user1 = User.objects.create_user(username="user1", password="pass1234")
        self.user2 = User.objects.create_user(username="user2", password="pass1234")
        self.user3 = User.objects.create_user(username="user3", password="pass1234")

        # Создаем жанры
        genre1 = Genre.objects.create(name="Action")
        genre2 = Genre.objects.create(name="Sci-Fi")

        # Создаем фильмы
        self.movie1 = Movie.objects.create(title="Матрица", year=1999)
        self.movie1.genres.add(genre1, genre2)

        self.movie2 = Movie.objects.create(title="Интерстеллар", year=2014)
        self.movie2.genres.add(genre2)

        self.movie3 = Movie.objects.create(title="Бойцовский клуб", year=1999)
        self.movie3.genres.add(genre1)

        # Создаем взаимодействия
        UserMovieInteraction.objects.create(
            user=self.user1, movie=self.movie1, viewed=True, rating=9
        )
        UserMovieInteraction.objects.create(
            user=self.user1, movie=self.movie2, viewed=True, rating=8
        )
        UserMovieInteraction.objects.create(
            user=self.user2, movie=self.movie1, viewed=True, rating=10
        )
        UserMovieInteraction.objects.create(
            user=self.user2, movie=self.movie3, viewed=True, rating=7
        )
        UserMovieInteraction.objects.create(
            user=self.user3, movie=self.movie2, viewed=True, rating=9
        )

        # Клиент для тестов веб-страниц
        self.client = Client()

    # ----------------------
    # Тесты алгоритмов
    # ----------------------
    def test_pagerank_recommendations(self):
        result = pagerank_recommendations(top_n=3)
        self.assertIsInstance(result, list)
        self.assertTrue(all("title" in r and "score" in r for r in result))

    def test_knn_recommendations(self):
        result = knn_recommendations(user_id=self.user1.id, top_n=2, k=2)
        self.assertIsInstance(result, list)
        self.assertTrue(all(isinstance(r, tuple) and len(r) == 2 for r in result))

    def test_collaborative_recommendations(self):
        result = collaborative_recommendations(user_id=self.user1.id, top_n=2)
        self.assertIsInstance(result, list)
        self.assertTrue(all(isinstance(r, tuple) and len(r) == 2 for r in result))

    # ----------------------
    # Тесты веб-страниц
    # ----------------------
    def test_recommendations_page_requires_login(self):
        response = self.client.get(reverse("recommendations"))
        self.assertEqual(response.status_code, 302)  # редирект на логин

        # Авторизуемся
        self.client.login(username="user1", password="pass1234")
        response = self.client.get(reverse("recommendations"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("recommended", response.context)

    def test_stats_page(self):
        self.client.login(username="user1", password="pass1234")
        response = self.client.get(reverse("stats"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("popular_movies", response.context)
        self.assertIn("pr_top5", response.context)
        self.assertIn("top_users", response.context)

    # ----------------------
    # Тесты API
    # ----------------------
    def test_recommendation_api(self):
        self.client.login(username="user1", password="pass1234")
        response = self.client.get(reverse("api_recommendations"))
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)
        if response.json():
            self.assertTrue("id" in response.json()[0])
            self.assertTrue("title" in response.json()[0])

    # ----------------------
    # Тесты RateMovieView
    # ----------------------
    def test_rate_movie_view(self):
        self.client.login(username="user1", password="pass1234")
        url = reverse(
            "rate_movie"
        )  # проверь, что в urls.py это имя url для RateMovieView

        data = {"movie": self.movie3.id, "rating": 10, "viewed": True, "liked": True}

        response = self.client.post(url, data, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(
            str(response.content, encoding="utf8"),
            {"status": "ok", "message": "Оценка сохранена"},
        )

        # Проверяем, что запись добавилась в БД
        interaction = UserMovieInteraction.objects.get(
            user=self.user1, movie=self.movie3
        )
        self.assertEqual(interaction.rating, 10)
        self.assertTrue(interaction.viewed)
        self.assertTrue(interaction.liked)

    # ----------------------
    # Тесты обычных страниц
    # ----------------------

    def test_home_page(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "rec_graph/home.html")

    def test_movie_list_page(self):
        response = self.client.get(reverse("movies_list"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "rec_graph/movie_list.html")
        self.assertIn("movies", response.context)

    def test_profile_requires_login(self):
        # Без логина должен быть редирект
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 302)

        # После логина доступ разрешён
        self.client.login(username="user1", password="pass1234")
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("interactions", response.context)
        self.assertIn("movies", response.context)

    def test_register_get(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "register.html")
        self.assertIn("form", response.context)

    def test_register_post(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "email": "newuser@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
            follow=True,
        )

        # После успешной регистрации должен быть редирект на home
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_graph_view(self):
        response = self.client.get(reverse("graph_view"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "rec_graph/graph_test.html")
        self.assertIn("nodes", response.context)
        self.assertIn("edges", response.context)
