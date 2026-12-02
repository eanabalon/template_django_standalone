"""DJANGO_ENV=development. Igual que local, con Postgres."""

import os

from .base import *

DEBUG = True

CORS_ALLOW_ALL_ORIGINS = True

db_schema = os.environ.get("DB_SCHEMA", "public")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql_psycopg2",
        "NAME": os.environ.get("DB_NAME"),
        "USER": os.environ.get("DB_USER"),
        "PASSWORD": os.environ.get("DB_PASSWORD"),
        "HOST": os.environ.get("DB_HOST"),
        "PORT": os.environ.get("DB_PORT", "5432"),
        "OPTIONS": {"options": f"-c search_path={db_schema}"},
    }
}
