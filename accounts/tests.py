from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class SignUpTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(reverse("signup"), {
            "first_name": "Arsh",
            "email": "Arsh@Example.com",
            "password1": "a-Strong-pass-123",
            "password2": "a-Strong-pass-123",
        })
        self.assertRedirects(response, reverse("dashboard"))
        user = User.objects.get()
        self.assertEqual(user.email, "arsh@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user(email="arsh@example.com", password="x-Strong-pass-1")
        response = self.client.post(reverse("signup"), {
            "first_name": "Arsh",
            "email": "ARSH@example.com",
            "password1": "a-Strong-pass-123",
            "password2": "a-Strong-pass-123",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.count(), 1)

    def test_weak_password_is_rejected(self):
        response = self.client.post(reverse("signup"), {
            "first_name": "Arsh",
            "email": "arsh@example.com",
            "password1": "12345678",
            "password2": "12345678",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.exists())


class LoginLogoutTests(TestCase):
    def setUp(self):
        User.objects.create_user(email="arsh@example.com", password="a-Strong-pass-123", first_name="Arsh")

    def test_login_with_email(self):
        response = self.client.post(reverse("login"), {
            "username": "arsh@example.com",
            "password": "a-Strong-pass-123",
        })
        self.assertRedirects(response, reverse("dashboard"))

    def test_wrong_password_fails(self):
        response = self.client.post(reverse("login"), {
            "username": "arsh@example.com",
            "password": "wrong",
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout(self):
        self.client.login(email="arsh@example.com", password="a-Strong-pass-123")
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)


class PageTests(TestCase):
    def test_home_page_loads(self):
        self.assertContains(self.client.get(reverse("home")), "Practice interviews")

    def test_dashboard_needs_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, reverse("login") + "?next=" + reverse("dashboard"))

    def test_dashboard_shows_name(self):
        User.objects.create_user(email="a@b.com", password="a-Strong-pass-123", first_name="Arsh")
        self.client.login(email="a@b.com", password="a-Strong-pass-123")
        self.assertContains(self.client.get(reverse("dashboard")), "Hi Arsh")
