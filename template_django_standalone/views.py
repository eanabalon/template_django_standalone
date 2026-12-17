import logging
import threading
import time

from django.conf import settings
from django.db import connections
from django.db.migrations.executor import MigrationExecutor
from django.http import JsonResponse

logger = logging.getLogger(__name__)

_cache_lock = threading.Lock()
_ready_cache: dict[str, object] = {"expires_at": 0.0, "is_ready": False}


def clear_healthcheck_cache() -> None:
    """Limpia la caché en memoria del endpoint de readiness."""
    with _cache_lock:
        _ready_cache["expires_at"] = 0.0
        _ready_cache["is_ready"] = False


def _no_store_json(payload: dict, status: int = 200) -> JsonResponse:
    response = JsonResponse(payload, status=status)
    response["Cache-Control"] = "no-store"
    return response


def _check_database_and_migrations() -> bool:
    """Verifica conectividad con la base de datos y ausencia de migraciones pendientes."""
    connection = connections["default"]
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        executor = MigrationExecutor(connection)
        targets = executor.loader.graph.leaf_nodes()
        if executor.migration_plan(targets):
            logger.warning("Healthcheck readiness falló: existen migraciones pendientes.")
            return False
        return True
    except Exception:
        logger.warning("Healthcheck readiness falló al verificar la base de datos.", exc_info=True)
        return False


def root_view(request):
    return JsonResponse({"service": "template-django-standalone", "status": "ok"})


def health_live_view(request):
    """Liveness probe: confirma que el proceso Django responde sin realizar I/O."""
    return _no_store_json({"status": "ok"}, status=200)


def health_ready_view(request):
    """Readiness probe: verifica DB y migraciones pendientes con caché corta en memoria."""
    ttl = float(getattr(settings, "HEALTHCHECK_CACHE_TTL", 3.0))
    now = time.monotonic()

    if ttl > 0:
        with _cache_lock:
            if now < float(_ready_cache["expires_at"]):
                is_ready = bool(_ready_cache["is_ready"])
                return _no_store_json(
                    {"status": "ok" if is_ready else "error"},
                    status=200 if is_ready else 503,
                )

    is_ready = _check_database_and_migrations()

    if ttl > 0:
        with _cache_lock:
            _ready_cache["is_ready"] = is_ready
            _ready_cache["expires_at"] = time.monotonic() + ttl

    return _no_store_json(
        {"status": "ok" if is_ready else "error"},
        status=200 if is_ready else 503,
    )
