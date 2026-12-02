"""ASGI config for template_django_standalone. HTTP only (sin Channels)."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "template_django_standalone.settings")

application = get_asgi_application()
