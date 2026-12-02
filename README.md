# Plantilla Django (repositorio único)

Proyecto mínimo para arrancar un backend Django fuera de un monorepo. Trae login, la ruta `/`, auditlog, filtros y settings por entorno. Las librerías las instala Poetry desde este `pyproject.toml`.

No incluye Channels, Redis, Daphne ni almacenamiento en GCS.

## Qué responde

| Ruta | Auth | Para qué |
|---|---|---|
| `GET /` | no | Salud del servicio. |
| `/admin/` | sesión Django | Administrar usuarios y grupos. |
| `POST /api/v1/token/` | no | Login. Body: `{"email", "password"}`. Devuelve `access` y `refresh`. |
| `POST /api/v1/token/refresh/` | no | Renueva el access token. |
| `GET /api/v1/user/me/` | Bearer | Usuario, grupos y codenames de permisos. |
| `/api/v1/docs/` | no | Swagger. |
| `/api/v1/redoc/` | no | Redoc. |

El detalle de permisos está en [docs/autorizacion.md](docs/autorizacion.md).

## Arranque con Poetry

Hace falta Python 3.10–3.12 y [Poetry 2](https://python-poetry.org/docs/).

```bash
cp .env.example .env
poetry install
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py runserver
```

`migrate` crea las tablas y los cuatro grupos. `createsuperuser` pide email y contraseña. Con `DJANGO_ENV=local` la base es SQLite (`db.sqlite3`).

```bash
curl http://127.0.0.1:8000/
# {"service":"template-django-standalone","status":"ok"}

curl -X POST http://127.0.0.1:8000/api/v1/token/ \
  -H "Content-Type: application/json" \
  -d '{"email":"tu-email","password":"tu-clave"}'
```

El header de las rutas protegidas es `Authorization: Bearer <access>`.

Tests:

```bash
poetry run pytest users/tests.py --rootdir=. -c pyproject.toml
```

Una librería nueva se agrega aquí, no en otro archivo:

```bash
poetry add nombre-paquete
```

## Arranque con Docker

El `Dockerfile` es para desarrollo local: Poetry instala las dependencias y el proceso es `runserver` en el puerto 8000, con `DJANGO_ENV=local`.

```bash
cp .env.example .env
docker build -t template-django-standalone .
docker run --rm -p 8000:8000 --env-file .env -v "$PWD":/app template-django-standalone
```

El volumen deja el código del host dentro del contenedor. Los paquetes quedan en el Python del sistema, así el montaje no los tapa.

Superusuario:

```bash
docker run --rm -it --env-file .env -v "$PWD":/app template-django-standalone \
  python manage.py createsuperuser
```

## Copiar la plantilla

El directorio, la carpeta interna y el módulo de settings tienen que coincidir. En `pyproject.toml` el nombre va en kebab-case.

1. Copia esta carpeta al repo nuevo.
2. Renombra `template_django_standalone/` al nombre del proyecto.
3. En `pyproject.toml`: `name` y `packages`.
4. Busca `template_django_standalone` en `manage.py`, settings, `wsgi.py`, `asgi.py`, `urls.py` y el `Dockerfile` (`DJANGO_SETTINGS_MODULE`).

## Seguir leyendo

- [Reglas para quien modifica el proyecto](AGENTS.md)
- [Settings y base de datos](docs/settings-y-base-de-datos.md)
- [Autorización y grupos](docs/autorizacion.md)
- [Librerías y cómo apagar DRF](docs/librerias.md)
- [Migraciones](docs/migraciones.md)
- [Docker](docs/docker.md)
