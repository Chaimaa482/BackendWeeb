from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase


User = get_user_model()


class AuthenticationApiTests(APITestCase):
    def test_signup_creates_inactive_user(self):
        response = self.client.post(
            reverse("signup"),
            {
                "first_name": "Ada",
                "last_name": "Lovelace",
                "email": "ada@example.com",
                "password": "StrongPassword123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        user = User.objects.get(email="ada@example.com")
        self.assertFalse(user.is_active)
        self.assertTrue(user.check_password("StrongPassword123!"))

    def test_signup_rejects_duplicate_email(self):
        User.objects.create_user(
            email="ada@example.com",
            password="StrongPassword123!",
            is_active=True,
        )

        response = self.client.post(
            reverse("signup"),
            {
                "first_name": "Ada",
                "last_name": "Lovelace",
                "email": "ada@example.com",
                "password": "AnotherPassword123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
