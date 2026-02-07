from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .forms import UserUpdateForm


class UserTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="testuser@example.com",
            password="testpassword",
            first_name="testname",
            last_name="testlastname",
        )

    def test_registration_success(self):
        response = self.client.post(
            reverse("create_user"),
            {
                "first_name": "New",
                "last_name": "User",
                "email": "newuser@example.com",
                "username": "newuser",
                "password1": "userpasswd",
                "password2": "userpasswd",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("login"))
        user = User.objects.get(username="newuser")
        self.assertEqual(user.username, "newuser")
        self.assertTrue(user.check_password("userpasswd"))

    def test_registration_duplicate_username(self):
        response = self.client.post(
            reverse("create_user"),
            {
                "first_name": "New2",
                "last_name": "User2",
                "email": "newuser2@example.com",
                "username": "testuser",
                "password1": "userpasswd",
                "password2": "userpasswd",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            "username",
            "A user with that username already exists.",
        )

    def test_registration_duplicate_email(self):
        response = self.client.post(
            reverse("create_user"),
            {
                "first_name": "New3",
                "last_name": "User3",
                "email": self.user.email,
                "username": "newuser3",
                "password1": "userpasswd",
                "password2": "userpasswd",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"], "email", "A user with that email already exists."
        )

    def test_registration_passwords_dont_match(self):
        response = self.client.post(
            reverse("create_user"),
            {
                "first_name": "New4",
                "last_name": "User4",
                "email": "newuser4@example.com",
                "username": "newuser4",
                "password1": "userpasswd",
                "password2": "Userpasswd",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            "password2",
            "The two password fields didn’t match.",
        )

    def test_registration_weak_password(self):
        response = self.client.post(
            reverse("create_user"),
            {
                "first_name": "New5",
                "last_name": "User5",
                "email": "newuser5@example.com",
                "username": "newuser5",
                "password1": "123",
                "password2": "123",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            "password2",
            "This password is too short. It must contain at least 8 characters.",
        )

    def test_login_success(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "testuser",
                "password": "testpassword",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("main_page"))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_incorrect_username(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "testuse",
                "password": "testpassword",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            None,
            "Please enter a correct username and password. Note that both fields may be case-sensitive.",
        )

    def test_login_incorrect_password(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "testuser",
                "password": "Testpassword",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            None,
            "Please enter a correct username and password. Note that both fields may be case-sensitive.",
        )

    def test_logout(self):
        self.client.login(username="testuser", password="testpassword")
        self.client.post(reverse("logout"))
        response = self.client.get(reverse("main_page"))
        self.assertFalse(response.context["user"].is_authenticated)

    def test_update_own_profile_get(self):
        self.client.login(username="testuser", password="testpassword")
        response = self.client.get(reverse("update_user", kwargs={"pk": self.user.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "users/update.html")
        self.assertIsInstance(response.context["form"], UserUpdateForm)

    def test_update_own_profile_post(self):
        self.client.login(username="testuser", password="testpassword")
        response = self.client.post(
            reverse("update_user", kwargs={"pk": self.user.pk}),
            {
                "first_name": "UpdatedName",
                "last_name": "UpdatedLastname",
                "username": "updateduser",
                "email": "updated@example.com",
                "password1": "",
                "password2": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response, reverse("update_user", kwargs={"pk": self.user.pk})
        )

        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "UpdatedName")
        self.assertEqual(self.user.username, "updateduser")

    def test_update_own_profile_change_password(self):
        self.client.login(username="testuser", password="testpassword")
        response = self.client.post(
            reverse("update_user", kwargs={"pk": self.user.pk}),
            {
                "first_name": "UpdatedName",
                "last_name": "UpdatedLastname",
                "username": "testuser",
                "email": "testuser@example.com",
                "password1": "NewStrongPass123!",
                "password2": "NewStrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 302)

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewStrongPass123!"))

    def test_update_other_profile_get_403(self):
        other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="otherpassword",
        )
        self.client.login(username="testuser", password="testpassword")
        response = self.client.get(reverse("update_user", kwargs={"pk": other_user.pk}))
        self.assertEqual(response.status_code, 403)

    def test_update_other_profile_post_403(self):
        other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="otherpassword",
        )
        self.client.login(username="testuser", password="testpassword")
        response = self.client.post(
            reverse("update_user", kwargs={"pk": other_user.pk}),
            {
                "first_name": "Hacked",
                "last_name": "Name",
                "username": "hacked",
                "email": "hacked@example.com",
                "password1": "newpass",
                "password2": "newpass",
            },
        )
        self.assertEqual(response.status_code, 403)

        other_user.refresh_from_db()
        self.assertNotEqual(other_user.first_name, "Hacked")

    def test_delete_own_profile_post(self):
        self.client.login(username="testuser", password="testpassword")
        user_id = self.user.id

        response = self.client.post(reverse("delete_user", kwargs={"pk": self.user.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("main_page"))

        with self.assertRaises(User.DoesNotExist):
            User.objects.get(id=user_id)

    def test_delete_other_profile_post_403(self):
        other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="otherpassword",
        )
        self.client.login(username="testuser", password="testpassword")
        response = self.client.post(
            reverse("delete_user", kwargs={"pk": other_user.pk})
        )
        self.assertEqual(response.status_code, 403)

        self.assertTrue(User.objects.filter(id=other_user.id).exists())
