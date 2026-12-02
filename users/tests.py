from django.test import TestCase


class RootViewTests(TestCase):
    def test_root_returns_ok(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"service": "template-django-standalone", "status": "ok"})


class TokenTests(TestCase):
    def test_obtain_pair_rejects_unknown_user(self):
        response = self.client.post(
            "/api/v1/token/",
            data={"email": "nadie@example.com", "password": "no-existe"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
