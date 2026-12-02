import os
from pathlib import Path

from dotenv import load_dotenv

# El .env tiene que cargarse antes de leer DJANGO_ENV. base.py lo vuelve a cargar.
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

# DJANGO_ENV elige el módulo. Default: local (SQLite).
# development y production importan base y reemplazan DATABASES por Postgres.
env = os.environ.get("DJANGO_ENV", "local")

if env == "production":
    from .production import *
elif env == "development":
    from .development import *
else:
    from .local import *
