"""DJANGO_ENV=local (default). SQLite definido en base.py. Archivos en disco."""

from .base import *

DEBUG = True

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

MEDIA_URL = "/media/"
STATIC_URL = "/static/"
