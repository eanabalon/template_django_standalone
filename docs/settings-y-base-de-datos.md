# Settings y base de datos

`DJANGO_SETTINGS_MODULE` apunta siempre a `template_django_standalone.settings` (el paquete, no a un archivo suelto). Al importarlo, lee el `.env` del proyecto y después la variable `DJANGO_ENV`, y carga un solo módulo.

| `DJANGO_ENV` | Módulo | Base de datos |
|---|---|---|
| vacío o `local` | `settings/local.py` | SQLite, archivo `db.sqlite3` en la raíz del proyecto |
| `development` | `settings/development.py` | Postgres |
| `production` | `settings/production.py` | Postgres |

`local.py`, `development.py` y `production.py` empiezan con `from .base import *`. Lo común (apps, middleware, CORS de desarrollo, JWT, idioma) está en `base.py`. Cada entorno pisa lo que cambia.

```
DJANGO_ENV
    -> settings/__init__.py
        -> local.py | development.py | production.py
            -> base.py
```

Si `DJANGO_ENV` trae otro valor, cae en `local`.

## SQLite (local)

No hay que levantar Postgres para programar. `base.py` define:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    },
}
```

`local.py` no toca `DATABASES`. Sí deja los archivos en disco (`FileSystemStorage`) y `DEBUG = True`.

Los tests del `BUILD` fijan `DJANGO_ENV=local` para usar esta base, no Postgres.

## Postgres (development y production)

Las dos leen las mismas variables:

| Variable | Uso | Default |
|---|---|---|
| `DB_NAME` | Nombre de la base | ninguno |
| `DB_USER` | Usuario | ninguno |
| `DB_PASSWORD` | Clave | ninguno |
| `DB_HOST` | Host | ninguno |
| `DB_PORT` | Puerto | `5432` |
| `DB_SCHEMA` | `search_path` de Postgres | `public` |

`DB_SCHEMA` arma la opción `options=-c search_path=<schema>`. Las tablas quedan en ese schema. Tiene que existir en Postgres antes del primer `migrate` (`CREATE SCHEMA IF NOT EXISTS ...`).

El default de `DB_SCHEMA` es `public`. Cámbialo en `.env` cuando la base use otro schema.

Motor: `django.db.backends.postgresql_psycopg2`. El paquete `psycopg2-binary` está en el `pyproject.toml` de este proyecto.

## Qué más cambia en production

- `SECRET_KEY` es obligatoria. Si falta, el proceso no arranca.
- `DEBUG` sale de la variable `DEBUG` (default `false`).
- `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` y `CSRF_TRUSTED_ORIGINS` salen solo del entorno. No se acepta cualquier origen.
- Con `USE_TLS=true` (default) Django redirige a HTTPS y marca las cookies como secure. Detrás de Cloud Run hace falta el header `X-Forwarded-Proto`; el setting `SECURE_PROXY_SSL_HEADER` lo lee.
- Estáticos: WhiteNoise. Media: disco local. Esta plantilla no configura GCS. Si más adelante hace falta un bucket, el backend está en [django-storages](https://django-storages.readthedocs.io/en/latest/backends/gcloud.html).

## Otras variables

| Variable | Dónde | Efecto |
|---|---|---|
| `SECRET_KEY` | `base.py` / `production.py` | Firma sesiones y JWT. En local puede ser la de `.env.example`. En production no. |
| `USE_DRF` | `base.py` | `true` (default) carga la API. Ver [librerias.md](librerias.md). |
| `TZ` | `base.py` | Zona horaria. Default `America/Santiago`. |
| `ALLOWED_HOSTS` | se suma a la lista de `base.py` | Lista separada por comas. |
| `CORS_ALLOWED_ORIGINS` | igual | Orígenes del front. |
| `CSRF_TRUSTED_ORIGINS` | igual | Orígenes confiables para el admin. |

El archivo `.env` de la raíz del proyecto se carga en `base.py` con `python-dotenv`. No lo subas al repo (está en `.gitignore`). Parte de `.env.example`.

Referencia de Django: [Settings](https://docs.djangoproject.com/en/5.2/topics/settings/) y [Databases](https://docs.djangoproject.com/en/5.2/ref/settings/#databases).
