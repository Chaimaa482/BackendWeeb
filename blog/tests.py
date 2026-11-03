from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Article


User = get_user_model()


class ArticleApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="author@example.com",
            password="StrongPassword123!",
            is_active=True,
        )

    def test_anonymous_user_can_list_published_articles(self):
        Article.objects.create(
            title="Published article",
            slug="published-article",
            content="Content",
            author=self.user,
            published=True,
        )
        Article.objects.create(
            title="Draft article",
            slug="draft-article",
            content="Content",
            author=self.user,
            published=False,
        )

        response = self.client.get(reverse("article-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["slug"], "published-article")

    def test_authenticated_user_can_create_article(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("article-list"),
            {
                "title": "New article",
                "slug": "new-article",
                "content": "Content",
                "excerpt": "Summary",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        article = Article.objects.get(slug="new-article")
        self.assertEqual(article.author, self.user)
