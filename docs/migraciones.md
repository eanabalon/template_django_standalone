# Migraciones

Django compara los modelos con los archivos de `migrations/` y aplica los que falten en la tabla `django_migrations`. Guía oficial: [Migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/).

## Qué trae la plantilla

`users/migrations/0001_initial.py` crea la tabla `user` (usuario custom, timestamps y `deleted_at`). Depende de la migración `auth.0012` porque el usuario se relaciona con grupos y permisos.

No hay que correr `makemigrations` para el primer arranque. Alcanza con:

```bash
poetry run python manage.py migrate
```

Eso aplica, en orden:

1. Apps de Django (`auth`, `admin`, `sessions`, `contenttypes`).
2. `auditlog` (tabla de cambios).
3. `users.0001_initial`.
4. La señal `post_migrate` de `users/permisos_iniciales_global.py`, que crea o actualiza los cuatro grupos. El detalle de qué permisos pone, y de que `set()` pisa ediciones manuales, está en [autorizacion.md](autorizacion.md).

La señal corre en cada `migrate`, no solo en el primero.

## Cuando agregues un modelo

Desde el directorio del proyecto, con el mismo entorno que uses para correrlo (`DJANGO_ENV` y el `.env`):

```bash
poetry run python manage.py makemigrations nombre_app
poetry run python manage.py migrate
```

Revisa el archivo generado antes de commitearlo. Si el modelo debe quedar en el historial, registra `auditlog.register(Modelo)` en su `models.py` y vuelve a migrar solo si auditlog pide columnas extra (en el uso normal no pide: escribe en su propia tabla).

`showmigrations` dice qué está aplicado:

```bash
poetry run python manage.py showmigrations
```

## Local vs Postgres

Con `DJANGO_ENV=local` las migraciones caen en `db.sqlite3`. Con `development` o `production` caen en el schema de `DB_SCHEMA`. Son historiales distintos: migrar en SQLite no migra Postgres.

El schema de Postgres tiene que existir antes. `search_path` no lo crea.

## En el contenedor

Al arrancar la imagen de desarrollo, el `Dockerfile` ejecuta `migrate --noinput` y después `runserver`. Con `DJANGO_ENV=local` eso aplica las migraciones sobre `db.sqlite3`.

Si una migración falla, el contenedor no llega a servir tráfico.
