"""WSGI config for template_django_standalone."""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "template_django_standalone.settings")

application = get_wsgi_application()
