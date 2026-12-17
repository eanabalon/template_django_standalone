from unittest.mock import patch

from django.db import OperationalError
from django.test import TestCase, override_settings
from django.urls import reverse

from template_django_standalone.views import clear_healthcheck_cache


class HealthcheckTests(TestCase):
    def setUp(self):
        clear_healthcheck_cache()

    def tearDown(self):
        clear_healthcheck_cache()

    def test_liveness_returns_ok_without_db_queries(self):
        with self.assertNumQueries(0):
            response = self.client.get(reverse("health-live"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_readiness_returns_ok_when_db_and_migrations_ok(self):
        response = self.client.get(reverse("health-ready"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_readiness_returns_503_on_db_error(self):
        with patch("template_django_standalone.views.connections") as mock_connections:
            mock_connections.__getitem__.return_value.cursor.side_effect = OperationalError(
                "db down"
            )
            response = self.client.get(reverse("health-ready"))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "error"})

    def test_readiness_returns_503_on_pending_migrations(self):
        with patch("template_django_standalone.views.MigrationExecutor") as mock_executor_cls:
            mock_executor = mock_executor_cls.return_value
            mock_executor.migration_plan.return_value = [("users", "0002_dummy")]
            response = self.client.get(reverse("health-ready"))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json(), {"status": "error"})

    @override_settings(HEALTHCHECK_CACHE_TTL=5.0)
    def test_readiness_uses_short_in_memory_cache(self):
        with patch(
            "template_django_standalone.views._check_database_and_migrations",
            return_value=True,
        ) as mock_check:
            first = self.client.get("/health/ready/")
            second = self.client.get("/health/ready/")

        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(mock_check.call_count, 1)

    @override_settings(
        ALLOWED_HOSTS=["api.ejemplo.cl"],
        SECURE_SSL_REDIRECT=True,
    )
    def test_healthcheck_bypasses_host_ssl_and_auditlog_middlewares(self):
        with patch(
            "template_django_standalone.middleware.AuditlogMiddleware.__call__"
        ) as mock_auditlog:
            live = self.client.get("/health/live/", HTTP_HOST="10.244.0.15:8000")
            ready = self.client.get("/health/ready/", HTTP_HOST="10.244.0.15:8000")

        self.assertEqual(live.status_code, 200)
        self.assertEqual(ready.status_code, 200)
        mock_auditlog.assert_not_called()

    def test_healthcheck_rejects_non_get_methods(self):
        response = self.client.post("/health/live/")
        self.assertEqual(response.status_code, 405)
