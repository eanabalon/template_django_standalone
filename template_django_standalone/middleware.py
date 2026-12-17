from auditlog.context import set_actor
from auditlog.middleware import AuditlogMiddleware as _AuditlogMiddleware
from django.http import HttpResponseNotAllowed
from django.utils.functional import SimpleLazyObject

from template_django_standalone.views import health_live_view, health_ready_view

HEALTHCHECK_PATHS = {
    "/health/live/": health_live_view,
    "/health/ready/": health_ready_view,
}


class HealthcheckMiddleware:
    """Atiende /health/live/ y /health/ready/ antes de Security, Common y Auditlog."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        view = HEALTHCHECK_PATHS.get(request.path_info)
        if view is None:
            return self.get_response(request)

        if request.method not in ("GET", "HEAD"):
            return HttpResponseNotAllowed(["GET", "HEAD"])

        return view(request)


class AuditlogMiddleware(_AuditlogMiddleware):
    def __call__(self, request):
        remote_addr = self._get_remote_addr(request)
        user = SimpleLazyObject(lambda: getattr(request, "user", None))
        context = set_actor(actor=user, remote_addr=remote_addr)

        with context:
            return self.get_response(request)
