"""Rutas. / y admin siempre. La API entra solo con USE_DRF."""

from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from template_django_standalone.views import health_live_view, health_ready_view, root_view

urlpatterns = [
    path("", root_view, name="root"),
    path("health/live/", health_live_view, name="health-live"),
    path("health/ready/", health_ready_view, name="health-ready"),
    path("admin/", admin.site.urls),
]

if settings.USE_DRF:
    from drf_yasg import openapi
    from drf_yasg.views import get_schema_view

    schema_view = get_schema_view(
        openapi.Info(
            title="template_django_standalone - ApiDoc",
            default_version="v1",
            description="Documentación API template_django_standalone",
        ),
        public=True,
    )
    urlpatterns += [
        path(
            "api/v1/docs/",
            schema_view.with_ui("swagger", cache_timeout=0),
            name="schema-swagger-ui",
        ),
        path("api/v1/redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
        path("api/v1/", include("users.urls")),
    ]
