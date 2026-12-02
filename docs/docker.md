# Docker

`Dockerfile` sirve para desarrollo local. No usa Pants. Instala Poetry 2.1.3, deja los paquetes en el Python del sistema (`POETRY_VIRTUALENVS_CREATE=false`) y arranca Django con `DJANGO_ENV=local` (SQLite).

```bash
cp .env.example .env
docker build -t template-django-standalone .
docker run --rm -p 8000:8000 --env-file .env -v "$PWD":/app template-django-standalone
```

Al arrancar corre `migrate --noinput` y después `runserver` en `0.0.0.0:8000`. Si la migración falla, el servidor no llega a escuchar.

El volumen `-v "$PWD":/app` muestra el código del host. Las librerías no viven en `/app`, así que el montaje no las esconde. `db.sqlite3` sí queda en el host, junto al código.

Superusuario, en otra terminal:

```bash
docker run --rm -it --env-file .env -v "$PWD":/app template-django-standalone \
  python manage.py createsuperuser
```

`.dockerignore` deja fuera `.venv`, `.env`, `db.sqlite3` y cachés. La imagen copia `poetry.lock` para instalar las mismas versiones que el lock.

`GET /` no pide login. Ahí se puede comprobar que el proceso responde.

Este contenedor no es el de producción: no corre Gunicorn ni `collectstatic`. El comando `run_gunicorn` sigue en el proyecto por si más adelante se arma una imagen de despliegue. Para Postgres hay que poner `DJANGO_ENV=development` o `production` y las variables `DB_*` del [settings](settings-y-base-de-datos.md). El `Dockerfile` fija `DJANGO_ENV=local`; para otro entorno, pásalo al `docker run -e DJANGO_ENV=development` (pisa el valor de la imagen).
